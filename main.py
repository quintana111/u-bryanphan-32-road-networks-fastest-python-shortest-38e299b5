"""32 Road Networks: fastest Python shortest paths.

Multi-source Dijkstra over all of a map's hubs at once. Roads are stored
in flat CSR arrays sorted by start node (counting sort), and heap entries
are packed into a single integer (distance << 13 | node, since N <= 5000
< 8192), so the heap compares one int per entry.

Reads T maps from the single file in MAKEFUN_INPUT_DIR (default /input)
and writes one "<reachable_count> <sum_of_shortest_distances>" line per
map to MAKEFUN_OUTPUT_DIR/<id>.out (default /output/<id>.out).
Python 3.13 standard library only; distances are exact Python ints.
"""

import os
import sys
from heapq import heappush, heappop
from itertools import accumulate

INF = 1 << 62
SHIFT = 13  # 2**13 = 8192 > max N (5000): packed key = dist << 13 | node
MASK = 8191


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if len(sys.argv) > 2:
        out_dir = sys.argv[2]
    out_path = os.environ.get("OUTPUT_PATH")

    names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    name = names[0] if names else os.listdir(in_dir)[0]
    stem = name[:-3] if name.endswith(".in") else name

    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    # One fast parse of every number in the file.
    a = list(map(int, data.split()))

    p = 1  # a[0] is T
    t = a[0]
    out_lines = []

    for _ in range(t):
        n = a[p]
        m = a[p + 1]
        s = a[p + 2]
        p += 3
        hubs = a[p:p + s]
        p += s
        end = p + 3 * m

        # --- CSR adjacency: counting sort of the roads by start node ---
        head = [0] * (n + 1)
        for j in range(p, end, 3):
            head[a[j] + 1] += 1
        head = list(accumulate(head))  # head[u] = first road index of u
        to = [0] * m
        wt = [0] * m
        cur = head[:]
        for j in range(p, end, 3):
            u = a[j]
            e = cur[u]
            cur[u] = e + 1
            to[e] = a[j + 1]
            wt[e] = a[j + 2]
        p = end

        # --- multi-source Dijkstra, packed single-int heap entries ---
        if m == 0 or s >= n:
            # No roads: only the hubs are reachable, all at distance 0.
            # Every node a hub: same answer, no search needed.
            out_lines.append(f"{s if m == 0 else n} 0")
            continue
        dist = [INF] * n
        heap = []
        push = heappush
        for h in hubs:
            dist[h] = 0
            push(heap, h)  # distance 0 packs to just the node id
        pop = heappop
        while heap:
            k = pop(heap)
            d = k >> SHIFT
            u = k & MASK
            if d != dist[u]:
                continue  # outdated entry
            for e in range(head[u], head[u + 1]):
                v = to[e]
                nd = d + wt[e]
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << SHIFT) | v)

        cnt = 0
        tot = 0
        for d in dist:
            if d != INF:
                cnt += 1
                tot += d
        out_lines.append(f"{cnt} {tot}")

    if out_path:
        out_file = out_path
    else:
        os.makedirs(out_dir, exist_ok=True)
        out_file = os.path.join(out_dir, stem + ".out")
    with open(out_file, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out_lines))
        f.write("\n")


if __name__ == "__main__":
    main()
