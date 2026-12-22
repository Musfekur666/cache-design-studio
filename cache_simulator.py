import random


def simulate(trace, size, block, ways):
    """LRU cache. ways=1 -> direct-mapped, ways=size//block -> fully associative.
    Returns hit ratio."""
    sets = size // block // ways
    cache = [[] for _ in range(sets)]
    hits = 0
    for addr in trace:
        blk = addr // block
        s, tag = blk % sets, blk // sets
        if tag in cache[s]:
            hits += 1
            cache[s].remove(tag)
        elif len(cache[s]) == ways:
            cache[s].pop(0)
        cache[s].append(tag)
    return hits / len(trace)


def amat(hit, t_cache=1, t_mem=100):
    return hit * t_cache + (1 - hit) * (t_cache + t_mem)


# Workloads (addresses of 4-byte integers)
random.seed(1)
N = 128
sequential = [4 * i for i in range(20000)]
rand      = [4 * random.randrange(65536) for _ in range(20000)]
row_major = [4 * (i * N + j) for i in range(N) for j in range(N)]
col_major = [4 * (i * N + j) for j in range(N) for i in range(N)]
conflict = [
    a for i in range(5000)
    for a in ((i % 64) * 4, 4096 + (i % 64) * 4)]
KB = 1024

print("1) Block size (4KB direct-mapped): sequential vs random hit ratio")
for b in (4, 16, 64, 128):
    print(
        f"   block={b:3}B  "
        f"seq={simulate(sequential, 4*KB, b, 1):.2%}  "
        f"rand={simulate(rand, 4*KB, b, 1):.2%}")

print("2) Associativity (4KB cache, 32B block, conflicting arrays)")
for w in (1, 2, 4):
    print(
        f"   {w}-way hit ratio = "
        f"{simulate(conflict, 4*KB, 32, w):.2%}")

print("3) Row-major vs column-major (128x128 array, 8KB 2-way)")
for name, t in (("row-major", row_major), ("col-major", col_major)):
    h = simulate(t, 8*KB, 32, 2)
    print(f"   {name}: hit={h:.2%}  AMAT={amat(h):.1f} cycles")
