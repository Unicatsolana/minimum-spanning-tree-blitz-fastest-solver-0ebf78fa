"""Exact MST total weight: fastest exact solver (benchmarked variants).

Reads the only file in /input (<id>.in: "n m" then m lines "u v w") and
writes one integer to /output/<id>.out: the MST total weight, or -1 when
the graph is disconnected. A single vertex answers 0; loops never join
the tree; weights and the total are exact Python integers (the answer
can exceed 2**63).

Speed choices, benchmarked against a plain tuple-Kruskal:
- Parsing: the input is digits separated by single spaces/newlines, so
  translating those separators to commas turns it into a JSON array of
  integers, which the standard library's C JSON scanner (the same one
  the json module uses) parses far faster than map(int, data.split()).
  Falls back to map(int, ...) if that scanner is unavailable.
- Ordering: argsort of the weights (sorted(range(m), key=ws.__getitem__))
  beats building and sorting (w, u, v) tuples or packed integers on
  sparse shapes, and wins by a wide margin when many weights repeat.
- Dense shapes (m > 8*n, e.g. a 390-clique): Kruskal stops after n-1
  accepted edges, so heapifying packed (w<<32)|(u<<16)|v integers and
  popping only until the tree is complete beats sorting every edge.
  n <= 50,000 < 2**16, so the packing is exact.
- Union-find is iterative with path halving and union by size, inlined
  in the scan loop; the scan exits as soon as n-1 edges are taken.
"""

import os

try:
    from _json import make_scanner as _make_scanner
except ImportError:  # pragma: no cover - _json ships with CPython
    _make_scanner = None

_SEP_TO_COMMA = bytes.maketrans(b" \n", b",,")


def _parse(data):
    """All integers in the input, as a list [n, m, u0, v0, w0, u1, ...]."""
    if _make_scanner is None:
        return list(map(int, data.split()))

    class _Context:
        pass

    ctx = _Context()
    ctx.object_hook = None
    ctx.object_pairs_hook = None
    ctx.parse_int = int
    ctx.parse_float = float
    ctx.parse_constant = int
    ctx.strict = True
    ctx.memo = {}
    scan = _make_scanner(ctx)
    text = data.translate(_SEP_TO_COMMA).decode()
    # The file ends with LF, which became a trailing comma; a final 0
    # closes the array and lands past the last edge, where the stride-3
    # slices below never read it as an endpoint or weight.
    if text.endswith(","):
        text = "[" + text + "0]"
    else:
        text = "[" + text + "]"
    return scan(text, 0)[0]


def _solve(nums):
    n = nums[0]
    m = nums[1]
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1

    if m > 8 * n:
        # Dense: heapify packed edges, pop only until the tree is done.
        from heapq import heapify, heappop

        edges = [
            (w << 32) | (u << 16) | v
            for u, v, w in zip(nums[2::3], nums[3::3], nums[4::3])
        ]
        heapify(edges)
        while edges:
            e = heappop(edges)
            uv = e & 4294967295
            u = uv >> 16
            v = uv & 65535
            ru = parent[u]
            if ru != u:
                while parent[ru] != ru:
                    parent[ru] = parent[parent[ru]]
                    ru = parent[ru]
                parent[u] = ru
            rv = parent[v]
            if rv != v:
                while parent[rv] != rv:
                    parent[rv] = parent[parent[rv]]
                    rv = parent[rv]
                parent[v] = rv
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += e >> 32
                taken += 1
                if taken == need:
                    return total
        return -1

    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]
    order = sorted(range(len(ws)), key=ws.__getitem__)
    for i in order:
        u = us[i]
        v = vs[i]
        ru = parent[u]
        if ru != u:
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            parent[u] = ru
        rv = parent[v]
        if rv != v:
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            parent[v] = rv
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += ws[i]
            taken += 1
            if taken == need:
                return total
    return -1


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    answer = _solve(_parse(data))
    stem = name[:-3] if name.endswith(".in") else name
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + stem + ".out", "w") as f:
        f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
