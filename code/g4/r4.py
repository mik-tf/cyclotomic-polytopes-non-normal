# Independent review checker for G4 (Lemma XX). Imports nothing from the repo scripts.
# usage: r4.py pairs.json nb nc [s]   (s = optional fourth prime, Lemma T tensor step)
import sys, json, itertools, time
from fractions import Fraction as F
from math import gcd, lcm
import numpy as np, sympy
t0 = time.time()
h = json.load(open(sys.argv[1]))[0]
NB, NC = int(sys.argv[2]), int(sys.argv[3]); S4 = int(sys.argv[4]) if len(sys.argv) > 4 else None
na, nb, nc = 3, 5, 7
cells0 = list(itertools.product(range(na), range(nb), range(nc)))
Y = {c: 1 - F(v) for c, v in zip(cells0, h['x'])}
A = {c: 0 for c in cells0}
for c, v in zip(h['S_cells'], h['a']): A[tuple(c)] = v
W = [[F(v) for v in row] for row in h['W']]; V = [[F(v) for v in row] for row in h['V']]; z = [F(v) for v in h['z']]
out = {}
# ---------- base checks (box) ----------
def linesums(T, shape):
    n = len(shape); ok = True
    for ax in range(n):
        others = [range(shape[k]) for k in range(n) if k != ax]
        for o in itertools.product(*others):
            s = 0
            for t in range(shape[ax]):
                c = list(o); c.insert(ax, t); s += T[tuple(c)]
            ok &= (s == 0)
    return ok
out['base_y_linesums'] = linesums(Y, (na, nb, nc))
out['base_max_y'] = str(max(Y.values())); out['base_tight_eq_S'] = sorted(c for c in cells0 if Y[c] == 1) == sorted(tuple(c) for c in h['S_cells'])
out['base_supp_a_in_S'] = all(Y[c] == 1 for c in cells0 if A[c] != 0)
ag = 0
for v in A.values(): ag = gcd(ag, v)
out['base_a_gcd'] = ag; out['base_a_vals'] = sorted(set(A.values()))
out['base_a_slices_c'] = sorted(set(c[2] for c in cells0 if A[c])); out['base_a_slices_b'] = sorted(set(c[1] for c in cells0 if A[c]))
def M2(T): return {(i, j): T[i][j] for i in range(len(T)) for j in range(len(T[0]))}
def tab_ok(T):
    n1, n2 = len(T), len(T[0])
    return all(sum(T[i]) == 0 for i in range(n1)) and all(sum(T[i][j] for i in range(n1)) == 0 for j in range(n2)) and all(abs(v) <= 1 for r in T for v in r)
out['W_ok'] = tab_ok(W); out['V_ok'] = tab_ok(V); out['z_ok'] = sum(z) == 0 and all(abs(v) <= 1 for v in z)
def potential(B, T, sgn):
    # B (n1 x n2 dict) = R_i + G_j on the cells where T != sgn; require complement connected (all rows, cols reached)
    n1 = 1 + max(i for i, _ in B); n2 = 1 + max(j for _, j in B)
    R = {0: F(0)}; G = {}; stack = [('r', 0)]
    while stack:
        t, u = stack.pop()
        if t == 'r':
            for j in range(n2):
                if T[u][j] == sgn: continue
                v = F(B[u, j]) - R[u]
                if j not in G: G[j] = v; stack.append(('c', j))
                elif G[j] != v: return None, 'inconsistent'
        else:
            for i in range(n1):
                if T[i][u] == sgn: continue
                v = F(B[i, u]) - G[u]
                if i not in R: R[i] = v; stack.append(('r', i))
                elif R[i] != v: return None, 'inconsistent'
    if len(R) < n1 or len(G) < n2: return None, 'disconnected'
    return (R, G), 'ok'
Bc = {(i, j): A[i, j, 0] for i in range(na) for j in range(nb)}
Bb = {(i, l): A[i, 0, l] for i in range(na) for l in range(nc)}
PW = {}; PV = {}
for s in (1, -1):
    PW[s], st1 = potential(Bc, W, s); PV[s], st2 = potential(Bb, V, s); out['potW%+d' % s] = st1; out['potV%+d' % s] = st2
# slice class: every axis-c slice must equal a potential off T^t(W) as well (same class as Bc) -- holds iff a is a relation; check anyway
for s in (1, -1):
    out['allslices_c_carry%+d' % s] = all(potential({(i, j): A[i, j, l] - Bc[i, j] for i in range(na) for j in range(nb)}, [[2] * nb] * na, 9)[0] is not None for l in range(nc))
corner = {}; cond = True
for s in (1, -1):
    for t in (1, -1):
        D = [A[i, 0, 0] - PW[t][0][i] - PV[s][0][i] for i in range(na)]
        off = set(D[i] for i in range(na) if s * t * z[i] != 1)
        cond &= len(off) == 1
        cst = next(iter(off)); corner[s, t] = [D[i] - cst for i in range(na)]
out['corner_condition'] = cond; out['corner_values'] = {str(k): [str(v) for v in c] for k, c in corner.items()}
# ---------- grow ----------
kb, kc = (NB - nb) // 2, (NC - nc) // 2
assert kb >= 0 and kc >= 0 and (NB - nb) % 2 == 0 and (NC - nc) % 2 == 0
jl = [('o', j) for j in range(nb)] + [(s, None) for _ in range(kb) for s in (1, -1)]
ll = [('o', l) for l in range(nc)] + [(t, None) for _ in range(kc) for t in (1, -1)]
Y2 = {}; A2 = {}
for i in range(na):
    for J, (sj, j) in enumerate(jl):
        for L, (tl, l) in enumerate(ll):
            if sj == 'o' and tl == 'o': y, a = Y[i, j, l], F(A[i, j, l])
            elif sj == 'o':  # (old j, L t)
                y = tl * W[i][j]; a = Bc[i, j] - PW[tl][0][i] - PW[tl][1][j]
            elif tl == 'o':  # (J s, old l)
                y = sj * V[i][l]; a = Bb[i, l] - PV[sj][0][i] - PV[sj][1][l]
            else:
                y = sj * tl * z[i]; a = corner[sj, tl][i]
            Y2[i, J, L] = y; A2[i, J, L] = a
cells = list(Y2)
out['grown_box'] = (na, NB, NC); out['grown_y_linesums'] = linesums(Y2, (na, NB, NC))
assert all(v.denominator == 1 for v in A2.values()); A2 = {c: int(v) for c, v in A2.items()}
g = 0
for v in A2.values(): g = gcd(g, v)
out['a2_gcd'] = g
S2 = [c for c in cells if Y2[c] == 1]
out['|S2|'] = len(S2); out['max_y2'] = str(max(Y2.values())); out['supp_a2_in_S2'] = all(Y2[c] == 1 for c in cells if A2[c])
out['d2_pos'] = any(v > 0 and v % 2 == 0 for v in A2.values()); out['d2_neg'] = any(v < 0 and v % 2 == 0 for v in A2.values())
out['h'] = sum(F(v % 2, 2) for v in A2.values() if v)
# ---------- tensor (Lemma T) ----------
if S4:
    mods = (na, NB, NC, S4)
    Yf = {}; Af = {}
    for c in cells:
        for u in range(S4):
            Yf[c + (u,)] = Y2[c] * (1 if u == 0 else F(-1, S4 - 1)); Af[c + (u,)] = A2[c] if u == 0 else 0
    S2 = [c for c in Yf if Yf[c] == 1]; out['|S_m|'] = len(S2)
else:
    mods = (na, NB, NC); Yf, Af = Y2, A2
m = 1
for v in mods: m *= v
out['m'] = m; out['min_y'] = str(min(Yf.values()))
def crt(c):
    return int(sympy.ntheory.modular.crt(list(mods), list(c))[0])
expo = {c: crt(c) for c in Yf}
assert len(set(expo.values())) == m
phi = int(sympy.totient(m)); Phi = [int(v) for v in sympy.Poly(sympy.cyclotomic_poly(m, sympy.Symbol('x'))).all_coeffs()[::-1]]
assert len(Phi) == phi + 1 and Phi[-1] == 1
Pl = np.array(Phi[:phi], dtype=np.int64)
Vm = np.zeros((m, phi), dtype=np.int64); v = np.zeros(phi, dtype=np.int64); v[0] = 1
for k in range(m):
    Vm[k] = v
    top = v[-1]; v = np.concatenate(([0], v[:-1])); v = v - top * Pl
out['basis_entries'] = sorted(set(np.unique(Vm).tolist()))
assert np.array_equal(v, Vm[0]), 'x^m != 1 mod Phi'
yv = [None] * m; av = np.zeros(m, dtype=np.int64)
for c, k in expo.items(): yv[k] = Yf[c]; av[k] = Af[c]
Lden = lcm(*[x.denominator for x in yv]); yi = np.array([int(x * Lden) for x in yv], dtype=np.int64)
out['linear_functional'] = bool(np.array_equal(Vm @ yi[:phi], yi))
out['relation_vanishes'] = bool(not np.any(av @ Vm))
out['tight_exact'] = sorted(k for k in range(m) if yv[k] == 1) == sorted(expo[c] for c in S2)
P = 2147483647
Mx = Vm[[expo[c] for c in S2]] % P
rank = 0; rows, cols = Mx.shape
for col in range(cols):
    piv = None
    nz = np.nonzero(Mx[rank:, col])[0]
    if len(nz) == 0: continue
    pr = rank + nz[0]; Mx[[rank, pr]] = Mx[[pr, rank]]
    inv = pow(int(Mx[rank, col]), P - 2, P); Mx[rank] = (Mx[rank] * inv) % P
    f = Mx[:, col].copy(); f[rank] = 0
    Mx = (Mx - np.outer(f, Mx[rank]) % P) % P
    rank += 1
    if rank == rows: break
out['rank_tight'] = rank; out['one_relation'] = rank == len(S2) - 1
out['secs'] = round(time.time() - t0, 1)
print(json.dumps({k: (str(v) if isinstance(v, F) else v) for k, v in out.items()}, default=str))
