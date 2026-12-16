# 32 Road Networks: Fastest Python Shortest Paths

Multi-source Dijkstra entry for the make.fun bounty
(`u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5`).

## What it does

Reads T maps from the single input file and, for each map, reports the
number of nodes reachable from any of its source hubs and the sum of
their shortest distances:

```
<reachable_count> <sum_of_shortest_distances>
```

one line per map, in input order.

## How it is fast

- **One fast parse:** every number in the input is read at once
  (`data.split()` + `map(int, ...)`), no line-by-line reading.
- **CSR adjacency:** roads are stored in flat `head` / `to` / `weight`
  arrays sorted by start node via counting sort, so relaxing a node is a
  tight scan over a contiguous slice.
- **Packed heap:** heap entries are a single integer
  `(distance << 13) | node` (N ≤ 5000 < 8192), so `heapq` compares one
  int per entry instead of a tuple.
- **One Dijkstra per map** from all hubs at once (never one run per hub),
  with stale-entry skipping; zero-weight edges, self-loops, parallel
  roads and distances beyond 2^32 all handled with exact Python ints.
- Only `heapq`, `itertools` and `os`/`sys` are imported (stdlib only);
  no `re`/`json`, keeping interpreter start-up cheap.

## How to run

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

Defaults are `/input` and `/output` when the variables are unset. The
input directory holds exactly one `<id>.in` file; the answer is written
to `<output dir>/<id>.out`. An `argv[2]` output directory or an
`OUTPUT_PATH` file path is also honoured if given.
