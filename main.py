import os
import sys

GEO = {}
DIG = ("0", "1", "2", "3", "4", "5", "6", "7", "8")


def geometry(n):
    g = GEO.get(n)
    if g is None:
        peers = []
        units = []
        for r in range(n):
            units.append(tuple(r * n + c for c in range(n)))
        for c in range(n):
            units.append(tuple(r * n + c for r in range(n)))
        for r in range(n):
            for c in range(n):
                p = [r * n + x for x in range(n) if x != c]
                p += [x * n + c for x in range(n) if x != r]
                peers.append(tuple(p))
        g = (tuple(peers), tuple(units))
        GEO[n] = g
    return g


def propagate(dom, stack, peers, less_nb, greater_nb):
    while stack:
        i = stack.pop()
        m = dom[i]
        if m == 0:
            return False
        if m & (m - 1) == 0:
            for j in peers[i]:
                mj = dom[j]
                if mj & m:
                    if mj == m:
                        return False
                    mj &= ~m
                    if mj == 0:
                        return False
                    dom[j] = mj
                    if mj & (mj - 1) == 0:
                        stack.append(j)
                    elif (less_nb[j] or greater_nb[j]) and (
                        m < (mj & -mj) or m.bit_length() > mj.bit_length()
                    ):
                        # only a changed bound can push an inequality neighbour
                        stack.append(j)
        nb = less_nb[i]
        if nb:
            keep = ~((1 << ((m & -m).bit_length())) - 1)
            for j in nb:
                mj = dom[j]
                nm = mj & keep
                if nm != mj:
                    if nm == 0:
                        return False
                    dom[j] = nm
                    stack.append(j)
        nb = greater_nb[i]
        if nb:
            keep = (1 << (m.bit_length() - 1)) - 1
            for j in nb:
                mj = dom[j]
                nm = mj & keep
                if nm != mj:
                    if nm == 0:
                        return False
                    dom[j] = nm
                    stack.append(j)
    return True


def hidden_singles(dom, units, peers, less_nb, greater_nb):
    changed = False
    for unit in units:
        once = 0
        twice = 0
        for i in unit:
            m = dom[i]
            twice |= once & m
            once |= m
        hidden = once & ~twice
        if hidden:
            for i in unit:
                m = dom[i]
                hit = m & hidden
                if hit and hit != m and hit & m == hit:
                    if hit & (hit - 1):
                        return None
                    dom[i] = hit
                    changed = True
                    if not propagate(dom, [i], peers, less_nb, greater_nb):
                        return None
    return changed


def search(dom, peers, units, less_nb, greater_nb):
    while True:
        best = -1
        best_size = 99
        for i, m in enumerate(dom):
            s = m.bit_count()
            if s == 0:
                return None
            if 1 < s < best_size:
                best_size = s
                best = i
                if s == 2:
                    break
        if best < 0:
            return dom
        hs = hidden_singles(dom, units, peers, less_nb, greater_nb)
        if hs is None:
            return None
        if hs:
            continue
        break
    m = dom[best]
    while m:
        bit = m & -m
        m ^= bit
        trial = dom[:]
        trial[best] = bit
        if propagate(trial, [best], peers, less_nb, greater_nb):
            got = search(trial, peers, units, less_nb, greater_nb)
            if got is not None:
                return got
    return None


def solve_one(a, pos):
    n = a[pos]
    k = a[pos + 1]
    pos += 2
    cells = n * n
    full = (1 << (n + 1)) - 2
    dom = [full] * cells
    for i in range(cells):
        v = a[pos + i]
        if v:
            dom[i] = 1 << v
    pos += cells
    less_nb = [[] for _ in range(cells)]
    greater_nb = [[] for _ in range(cells)]
    seed = [i for i in range(cells) if dom[i] != full]
    for _ in range(k):
        r1, c1, r2, c2 = a[pos], a[pos + 1], a[pos + 2], a[pos + 3]
        pos += 4
        x = r1 * n + c1
        y = r2 * n + c2
        less_nb[x].append(y)
        greater_nb[y].append(x)
        seed.append(x)
        seed.append(y)
    peers, units = geometry(n)
    if not propagate(dom, seed, peers, less_nb, greater_nb):
        return pos, ""
    got = search(dom, peers, units, less_nb, greater_nb)
    rows = []
    for r in range(n):
        base = r * n
        rows.append(" ".join(DIG[got[base + c].bit_length() - 1] for c in range(n)))
    return pos, "\n".join(rows)


def main():
    if os.path.isdir("/input"):
        name = os.listdir("/input")[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        a = list(map(int, data.split()))
        out = []
        pos = 1
        for _ in range(a[0]):
            pos, text = solve_one(a, pos)
            out.append(text)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as f:
            f.write("\n".join(out) + "\n")
    else:
        a = list(map(int, sys.stdin.buffer.read().split()))
        out = []
        pos = 1
        for _ in range(a[0]):
            pos, text = solve_one(a, pos)
            out.append(text)
        sys.stdout.write("\n".join(out) + "\n")


main()
