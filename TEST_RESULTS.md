# Test results

Solver: Kruskal. Parsing via the standard library C JSON scanner after
translating space/newline separators to commas (fallback
`map(int, data.split())`), weight argsort
(`sorted(range(m), key=ws.__getitem__)`), iterative path-halving
union-find with union by size, early exit at n-1 taken edges. Dense
graphs (m > 8*n) heapify packed `(w<<32)|(u<<16)|v` edges and pop only
until the tree is complete instead of sorting every edge.

Variants benchmarked and rejected: (w,u,v) tuple sort, packed-int sort
on sparse shapes, bytes-weight (len,w,u,v) tuples, heap on sparse
shapes, no-size union, index-arithmetic instead of stride-3 slices,
`json.loads` (same parse speed, ~9 ms more import on this VM),
regex/eval parsing.

## Correctness

- All 7 public examples match reference output exactly, including
  p1-practice (17600 vertices, 50600 edges) -> 16852277187083699135348
  and ex5-edges (loops, repeated edges, weight 2^62-1, answer > 2^63)
  -> 13844065254536904701.
- 3000 random small graphs (n<=14, loops, multi-edges, disconnected,
  weights 0 / 1-3 / up to 2^62-1 / 2^53..2^54) match a plain reference
  Kruskal.
- 300 random dense graphs (m=30*n, exercising the heap path) match the
  reference.
- Edge cases: n=1 -> 0 (also with a loop), m=0 with n>1 -> -1, missing
  trailing newline, two 2^62-1 tree edges summing past 2^63.

## Speed vs plain Kruskal

In-process, min of 7 interleaved runs, parse included, on this shared
VM (absolute times are inflated; ratios are the point). Synthetic
graphs match the 8 hidden-test shapes described in competition.yaml.

| shape | plain | final | speedup |
|---|---|---|---|
| practice 17600v 50600e | 109.1 ms | 65.7 ms | 1.66x |
| dense 390-clique 77865e | 126.6 ms | 52.2 ms | 2.42x |
| equal weights 1-3, 27720v 87120e | 193.6 ms | 60.2 ms | 3.22x |
| chain 49800v ~59000e | 121.1 ms | 77.3 ms | 1.57x |
| star 39600v 58079e | 131.3 ms | 81.0 ms | 1.62x |
| disconnected isolated 21120v 60720e | 129.9 ms | 80.4 ms | 1.61x |
| loops/repeated 17160v ~55ke | 107.9 ms | 71.0 ms | 1.52x |
| zeros+giants 21120v 60720e | 123.3 ms | 68.1 ms | 1.81x |
| disconnected 2-comp 49800v 59000e | 131.1 ms | 87.7 ms | 1.50x |
| total (sum of mins) | 1173.8 ms | 643.6 ms | 1.82x |

All answers agreed with the plain solver on every shape.
