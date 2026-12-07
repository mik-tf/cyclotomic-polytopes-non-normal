# compare_inputs.py: prints the inputs that g4/r4.py and g2/verify.py read, next to Appendix A of the paper
# and code/certificates/c385_face.json.
# usage: python3 -I compare_inputs.py PAPER.md PAIRS.json HIT.json
#   PAPER.md    the paper (Appendix A is read from it; c385_face.json resolved beside it)
#   PAIRS.json  the file r4.py reads for B (r4.py line 8: first entry of the list)
#   HIT.json    the file verify.py reads for 385 (verify.py line 95: every entry; the first is compared)
# Standard library only. Reads files, compares numbers, changes nothing.
# exit code: 0 every comparison EQUAL, 1 some comparison DIFFERENT, 2 a file or a block could not be read.
import sys, re, json, hashlib, itertools
from fractions import Fraction as F
from pathlib import Path

def sha_bytes(b): return hashlib.sha256(b).hexdigest()

def appendix(text):
    return text[text.index('# Appendix A'):]

def parse_latex_arrays(app_text):
    """Extract all \\begin{array}...\\end{array} tables in Appendix A as lists of row-cell lists (header dropped)."""
    out = []
    for m in re.finditer(r'\\begin\{array\}\{[^}]*\}(.*?)\\end\{array\}', app_text, re.S):
        rows = []
        for ln in m.group(1).splitlines():
            st = ln.strip()
            if not st or r'\hline' in st or '&' not in st:
                continue
            row_str = st.split(r'\\')[0].strip()
            if row_str:
                rows.append([c.strip() for c in row_str.split('&')])
        out.append(rows)
    return out

def arr_to_int_rows(rows, dots=False):
    out = []
    for cells in rows:
        vals = []
        for t in cells[1:]:
            if dots and t in ('.', r'\cdot'):
                vals.append(None)
            else:
                vals.append(int(t))
        out.append(vals)
    return out

def flat(G):
    return [G[i][j][l] for i in range(len(G)) for j in range(len(G[0])) for l in range(len(G[0][0]))]

DIFF = []
def cmp(name, ok):
    print('%-66s %s' % (name, 'EQUAL' if ok else 'DIFFERENT'))
    if not ok: DIFF.append(name)

def main(argv):
    if len(argv) != 4:
        print(__doc__); return 2
    paper, pairs, hit = argv[1], argv[2], argv[3]
    try:
        raw = open(paper, 'rb').read(); text = raw.decode('utf-8')
        app_text = appendix(text)
        arrs = parse_latex_arrays(app_text)
        # Arrays: 0..3 facet (2y, a, S, alpha); 4..6 B_Y (3 slices); 7..9 B_A (3 slices); 10 W; 11 V; 12 tight385
        Y = [arr_to_int_rows(arrs[k], False) for k in (4, 5, 6)]
        A = [arr_to_int_rows(arrs[k], True) for k in (7, 8, 9)]
        W = arr_to_int_rows(arrs[10], False)
        V = arr_to_int_rows(arrs[11], False)
        c385_path = Path(paper).resolve().parent / 'code' / 'certificates' / 'c385_face.json'
        rc385 = c385_path.read_bytes()
        c385 = json.loads(rc385)
        Y5, A5 = c385['y_scaled'], c385['a_grid']
        # Also parse the 52 tight cells printed in Appendix A.3 (array 12)
        printed385 = {}
        for cells in arrs[12]:
            for g in range(0, len(cells), 3):
                mc = re.fullmatch(r'\((\d+),(\d+),(\d+)\)', cells[g])
                printed385[(int(mc.group(1)), int(mc.group(2)), int(mc.group(3)))] = (int(cells[g + 1]), int(cells[g + 2]))
        rp = open(pairs, 'rb').read(); hp = json.loads(rp)
        rh = open(hit, 'rb').read(); hh = json.loads(rh)
        hp = hp[0] if isinstance(hp, list) else hp
        first_hit = hh[0] if isinstance(hh, list) else hh
    except Exception as e:
        print('CANNOT READ: %s: %s' % (type(e).__name__, e)); return 2
    print('paper     sha256 %s' % sha_bytes(raw))
    print('Appendix A: %d LaTeX arrays, sha256 of the section %s' % (len(arrs), sha_bytes(app_text.encode())))
    print('c385_face sha256 %s' % sha_bytes(rc385))
    print('pairs     sha256 %s' % sha_bytes(rp))
    print('hit       sha256 %s (entries: %d)' % (sha_bytes(rh), len(hh) if isinstance(hh, list) else 1))

    # ---- B: what r4.py reads (r4.py lines 8-15): x, S_cells, a, W, V, z
    h = hp
    print('\nr4.py reads for B, from the first entry of the pairs file: keys x, S_cells, a, W, V, z; box (3, 5, 7) typed in r4.py')
    cells = list(itertools.product(range(3), range(5), range(7)))
    a_rec = [int(v) for v in h['a']]
    tight_p = [c for c in cells if Y[c[0]][c[1]][c[2]] == 7]
    a_p = {c: (A[c[0]][c[1]][c[2]] or 0) for c in cells}
    cells_with_number = [c for c in cells if A[c[0]][c[1]][c[2]] is not None]
    cmp('B: 7*(1-x) == Appendix A y grid', [7 * (1 - F(v)) for v in h['x']] == [F(v) for v in flat(Y)])
    rec_a = {tuple(c): v for c, v in zip(h['S_cells'], a_rec) if v}
    pap_a = {c: v for c, v in a_p.items() if v}
    cmp('B: nonzero relation (S_cells, a) == Appendix A relation (up to sign)', rec_a == pap_a or {c: -v for c, v in rec_a.items()} == pap_a)
    cmp('B: S_cells == cells with y = 7 of Appendix A', sorted(tuple(c) for c in h['S_cells']) == sorted(tight_p))
    cmp('B: S_cells == cells with a number in the relation grid', sorted(tuple(c) for c in h['S_cells']) == sorted(cells_with_number))
    cmp('B: W == Appendix A W', h['W'] == W)
    cmp('B: V == Appendix A V', h['V'] == V)
    cmp('B: z == (1, -1/2, -1/2) of the paper', [F(x) for x in h['z']] == [F(1), F(-1, 2), F(-1, 2)])

    # ---- 385: what verify.py reads (verify.py lines 40-92, 95): p, q, r, x, S_exps, a, d
    h = first_hit
    pp, q, r = h['p'], h['q'], h['r']; m = pp * q * r
    print('\nverify.py reads for 385, from the hit file: keys p, q, r, x, S_exps, a, d')
    a_rec = [int(v) for v in h['a']]
    cells5 = list(itertools.product(range(pp), range(q), range(r)))
    ex = lambda c: (m // pp * c[0] + m // q * c[1] + m // r * c[2]) % m
    tight5 = [c for c in cells5 if Y5[c[0]][c[1]][c[2]] == 11760]
    num5 = [c for c in cells5 if A5[c[0]][c[1]][c[2]] is not None]
    ap = {ex(c): (A5[c[0]][c[1]][c[2]] or 0) for c in num5}
    cmp('385: box (p, q, r) == (5, 7, 11)', (pp, q, r) == (5, 7, 11))
    cmp('385: 11760*(1-x) == c385_face.json y grid', [11760 * (1 - F(v)) for v in h['x']] == [F(v) for v in flat(Y5)])
    cmp('385: S_exps == exponents of the cells with y = 11760', sorted(ex(c) for c in tight5) == sorted(h['S_exps']))
    cmp('385: S_exps == exponents of the cells with a number in a_grid', sorted(ex(c) for c in num5) == sorted(h['S_exps']))
    mine = {k: v for k, v in zip(h['S_exps'], a_rec) if v}
    pap = {k: v for k, v in ap.items() if v}
    cmp('385: nonzero relation (S_exps, a) == c385_face.json (up to sign)', mine == pap or {k: -v for k, v in mine.items()} == pap)
    cmp('385: Appendix A.3 52-cell table == c385_face.json tight cells',
        printed385 == {c: (ex(c), A5[c[0]][c[1]][c[2]]) for c in num5})

    print('\n%d comparison(s) DIFFERENT' % len(DIFF))
    return 1 if DIFF else 0

if __name__ == '__main__':
    sys.exit(main(sys.argv))
