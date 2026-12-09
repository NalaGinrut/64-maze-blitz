"""Fast exact shortest paths for batches of grid mazes.

Reads every /input/<id>.in and writes /output/<id>.out: one line per
maze, the fewest 4-directional steps from S to E, or -1 if E cannot be
reached. Most mazes use a bit-parallel frontier packed one bit per cell;
mazes built from near-solid rows (long corridors, serpents, spirals) use
a flat byte-array frontier search instead. Standard library only.
"""

import os

OPEN = bytes.maketrans(b".#SE", b"1011")
WALL = bytes.maketrans(b".#SE", b"\x00\x01\x00\x00")


def bitset_bfs(avail, s, e, w):
    """Breadth-first search whose whole frontier is one Python integer.

    Cells are packed one bit each, with one padding column on either
    side of every row, so horizontal moves shift by one bit and vertical
    moves by the row width. Wall and padding bits stay zero in the
    available mask, which blocks moves out of the grid.
    """
    f = 1 << s
    ebit = 1 << e
    avail &= ~f
    d = 0
    while True:
        d += 1
        f = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & avail
        if not f:
            return -1
        if f & ebit:
            return d
        avail ^= f


def frontier_bfs(seen, s, e, w):
    """Level-by-level BFS over a wall-padded flat byte array."""
    front = [s]
    d = 0
    while front:
        nxt = []
        ap = nxt.append
        d += 1
        for p in front:
            q = p - 1
            if not seen[q]:
                seen[q] = 1
                ap(q)
            q = p + 1
            if not seen[q]:
                seen[q] = 1
                ap(q)
            q = p - w
            if not seen[q]:
                seen[q] = 1
                ap(q)
            q = p + w
            if not seen[q]:
                seen[q] = 1
                ap(q)
        if seen[e]:
            return d
        front = nxt
    return -1


def solve_maze(r, c, rows):
    w = c + 2
    segs = []
    s = e = -1
    fullrows = 0
    for i in range(r - 1, -1, -1):
        row = rows[i]
        if row.count(b"#") >= c - 1:
            fullrows += 1
        if s < 0:
            j = row.find(b"S")
            if j >= 0:
                s = i * w + c - j
        if e < 0:
            j = row.find(b"E")
            if j >= 0:
                e = i * w + c - j
        segs.append(b"0" + row.translate(OPEN) + b"0")

    # Long corridors make the bit-parallel search pay once per step; when
    # many rows are solid, run the flat frontier search instead.
    if fullrows * 8 > r:
        seen = bytearray(b"\x01") * (w * (r + 2))
        for i in range(r):
            o = (i + 1) * w + 1
            seen[o:o + c] = rows[i].translate(WALL)
        i = s // w
        sf = (i + 1) * w + 1 + (c - (s - i * w))
        i = e // w
        ef = (i + 1) * w + 1 + (c - (e - i * w))
        return frontier_bfs(seen, sf, ef, w)

    return bitset_bfs(int(b"".join(segs), 2), s, e, w)


def solve(data):
    toks = data.split()
    t = int(toks[0])
    p = 1
    out = []
    for _ in range(t):
        r = int(toks[p])
        c = int(toks[p + 1])
        p += 2
        rows = toks[p:p + r]
        p += r
        out.append(solve_maze(r, c, rows))

    return ("\n".join(map(str, out)) + "\n").encode()


def main():
    src = "/input"
    dst = "/output"
    for name in os.listdir(src):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(src, name), "rb") as f:
            data = f.read()
        with open(os.path.join(dst, name[:-3] + ".out"), "wb") as f:
            f.write(solve(data))


if __name__ == "__main__":
    main()
