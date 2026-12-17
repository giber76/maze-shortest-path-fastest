import os

# Translation tables, applied to a whole maze at C speed.
# OPEN: wall '#' and the newline at each row end become 0, every open
# cell ('.', 'S', 'E') becomes 1.  The newline column then acts as a
# wall column, so a step left/right can never wrap to the next row.
OPEN = bytes(0 if i in (35, 10) else 1 for i in range(256))
# BIT: wall/newline become '0', open cells become '1', so the translated
# maze parses as one big binary integer, one bit per cell.
BIT = bytes(48 if i in (35, 10) else 49 for i in range(256))


def uni(seg, w, s, e):
    """Plain level BFS on a byte grid (small mazes)."""
    g = bytearray(w) + bytearray(seg.translate(OPEN)) + bytearray(w)
    s += w
    e += w
    g[s] = 0
    frontier = [s]
    d = 0
    while frontier:
        d += 1
        nf = []
        ap = nf.append
        for p in frontier:
            q = p - 1
            if g[q]:
                if q == e:
                    return d
                g[q] = 0
                ap(q)
            q = p + 1
            if g[q]:
                if q == e:
                    return d
                g[q] = 0
                ap(q)
            q = p - w
            if g[q]:
                if q == e:
                    return d
                g[q] = 0
                ap(q)
            q = p + w
            if g[q]:
                if q == e:
                    return d
                g[q] = 0
                ap(q)
        frontier = nf
    return -1


def uni_list(seg, w, s, e):
    """Level BFS on a list grid; fastest per cell on corridor mazes
    (perfect mazes, serpentines) where the search visits most cells."""
    g = [0] * w + list(seg.translate(OPEN)) + [0] * w
    s += w
    e += w
    g[s] = 0
    frontier = [s]
    d = 0
    while frontier:
        d += 1
        nf = []
        ap = nf.append
        for p in frontier:
            q = p - 1
            if g[q]:
                if q == e:
                    return d
                g[q] = 0
                ap(q)
            q = p + 1
            if g[q]:
                if q == e:
                    return d
                g[q] = 0
                ap(q)
            q = p - w
            if g[q]:
                if q == e:
                    return d
                g[q] = 0
                ap(q)
            q = p + w
            if g[q]:
                if q == e:
                    return d
                g[q] = 0
                ap(q)
        frontier = nf
    return -1


def bidir_init(seg, w, s, e):
    """Two byte grids, one per search side.  In each grid 0 is a wall,
    1 is unclaimed open, 2 is claimed by that side.  A side expanding
    into a cell the other grid marks 2 has met the other search."""
    ga = bytearray(w) + bytearray(seg.translate(OPEN)) + bytearray(w)
    gb = bytearray(ga)
    s += w
    e += w
    ga[s] = 2
    gb[e] = 2
    return [ga, gb, [s], [e], 0, 0, w, 0, 0]


def bidir_run(st, budget):
    """Expand the smaller frontier a level at a time.  Returns the
    distance, -1 for no path, or None if the claim budget ran out
    first (state is kept, so a later call resumes where this stopped).
    Expanding the smaller frontier means a side shut in a small region
    is exhausted after exploring only that region."""
    ga, gb, fa, fb, da, db, w = st[:7]
    spent = 0
    levels = 0
    while fa and fb:
        if len(fa) <= len(fb):
            da += 1
            spent += len(fa)
            levels += 1
            nf = []
            ap = nf.append
            g = ga
            o = gb
            for p in fa:
                q = p - 1
                if g[q] == 1:
                    if o[q] == 2:
                        return da + db
                    g[q] = 2
                    ap(q)
                q = p + 1
                if g[q] == 1:
                    if o[q] == 2:
                        return da + db
                    g[q] = 2
                    ap(q)
                q = p - w
                if g[q] == 1:
                    if o[q] == 2:
                        return da + db
                    g[q] = 2
                    ap(q)
                q = p + w
                if g[q] == 1:
                    if o[q] == 2:
                        return da + db
                    g[q] = 2
                    ap(q)
            fa = nf
        else:
            db += 1
            spent += len(fb)
            levels += 1
            nf = []
            ap = nf.append
            g = gb
            o = ga
            for p in fb:
                q = p - 1
                if g[q] == 1:
                    if o[q] == 2:
                        return da + db
                    g[q] = 2
                    ap(q)
                q = p + 1
                if g[q] == 1:
                    if o[q] == 2:
                        return da + db
                    g[q] = 2
                    ap(q)
                q = p - w
                if g[q] == 1:
                    if o[q] == 2:
                        return da + db
                    g[q] = 2
                    ap(q)
                q = p + w
                if g[q] == 1:
                    if o[q] == 2:
                        return da + db
                    g[q] = 2
                    ap(q)
            fb = nf
        if spent > budget:
            st[2] = fa
            st[3] = fb
            st[4] = da
            st[5] = db
            st[7] += spent
            st[8] += levels
            return None
    return -1


def bitset(seg, w, s, e, cap):
    """Ball dilation over one big integer: the frontier is every cell
    within d steps of S, grown a step at a time by four shifts (the
    newline column is a 0 bit, so sideways shifts cannot wrap rows).
    Each level costs a few C operations on the whole grid, which wins
    when the path is short relative to the grid.  Returns None if the
    path is longer than cap, so the caller can fall back to BFS."""
    n = len(seg)
    open_bits = int(seg.translate(BIT), 2)
    f = 1 << (n - 1 - s)
    target = 1 << (n - 1 - e)
    d = 0
    while True:
        if f & target:
            return d
        if d >= cap:
            return None
        nf = ((f << 1) | (f >> 1) | (f << w) | (f >> w) | f) & open_bits
        if nf == f:
            return -1
        f = nf
        d += 1


def solve(seg):
    if seg.endswith(b"\n"):
        seg = seg[:-1]
    nl = seg.find(10)
    c = nl if nl >= 0 else len(seg)
    w = c + 1
    s = seg.find(83)
    e = seg.find(69)
    n = len(seg)
    manh = abs(s // w - e // w) + abs(s % w - e % w)
    if manh == 1:
        return 1
    if n < 2000:
        return uni(seg, w, s, e)
    rows = (n + 1) // w
    cells = rows * c
    walls = seg.count(35)
    open_cells = cells - walls
    density = walls / cells
    # Expected path length as a multiple of the Manhattan distance,
    # by wall density: near 1 on open grids, large on perfect mazes.
    if density < 0.20:
        factor = 1.05
    elif density < 0.30:
        factor = 1.25
    elif density < 0.35:
        factor = 1.6
    elif density < 0.40:
        factor = 2.2
    elif density < 0.46:
        factor = 3.5
    else:
        factor = 9.0
    # Bitset cost grows with path length times grid size; BFS cost
    # grows with cells visited.  The constant is the measured ratio.
    if manh * factor * n < 1250 * open_cells:
        # A short budgeted bidirectional search first: it settles
        # mazes where one side is shut in a small region, and mazes
        # where S and E are close, for a fraction of the bitset cost.
        st = bidir_init(seg, w, s, e)
        ans = bidir_run(st, 1500)
        if ans is not None:
            return ans
        ans = bitset(seg, w, s, e, 1400 * open_cells // n + 50)
        if ans is not None:
            return ans
        return bidir_run(st, 1 << 62)
    # High density (perfect / looped / serpentine) or a path too long
    # for the bitset: bidirectional BFS.  If its frontiers stay tiny
    # over a first budgeted stretch, the maze is corridor-like
    # (serpentine, long thin grid) and plain list BFS, which visits
    # each cell once with the cheapest inner loop, finishes faster
    # from scratch than the two-sided search would.
    st = bidir_init(seg, w, s, e)
    ans = bidir_run(st, 1200)
    if ans is not None:
        return ans
    if len(st[2]) + len(st[3]) <= 8:
        return uni_list(seg, w, s, e)
    return bidir_run(st, 1 << 62)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    answers = [str(solve(seg)) for seg in data.split(b"\n\n")]
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(out_dir, out_name), "wb") as fh:
        fh.write(("\n".join(answers) + "\n").encode())


main()
