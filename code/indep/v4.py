# Step 5: all ways to write target=(beta,13) as nonneg integer comb of tight roots = integer points on line c0 + t*a
import json, random, os
from fractions import Fraction as F
R=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'roots.json'))); V=R['V']; T=R['T']
a=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'dep.json')))['a']
D=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','run1','counterexample.json')))
cols=[V[k]+[1] for k in T]
def particular(target):
    # solve sum c_j cols[j] = target exactly (rank 48, consistent system)
    n=49; A=[[F(cols[j][i]) for j in range(n)]+[F(target[i])] for i in range(49)]; piv=[]; r=0
    for c in range(n):
        p=next((i for i in range(r,49) if A[i][c]!=0),None)
        if p is None: continue
        A[r],A[p]=A[p],A[r]; pv=A[r][c]; A[r]=[x/pv for x in A[r]]
        for i in range(49):
            if i!=r and A[i][c]!=0: f=A[i][c]; A[i]=[x-f*z for x,z in zip(A[i],A[r])]
        piv.append(c); r+=1
    assert all(A[i][n]==0 for i in range(r,49)), "inconsistent: target not in span"
    sol=[F(0)]*n
    for i,pc in enumerate(piv): sol[pc]=A[i][n]
    return sol
def all_reps(beta,k):
    c0=particular(list(beta)+[k])
    assert [sum(c0[j]*cols[j][i] for j in range(49)) for i in range(49)]==list(beta)+[k]
    # c0+t*a >= 0  ->  t interval
    lo=max((-c0[j]/a[j] for j in range(49) if a[j]>0),default=None)
    hi=min((-c0[j]/a[j] for j in range(49) if a[j]<0),default=None)
    if any(c0[j]<0 for j in range(49) if a[j]==0): return c0,lo,hi,[]
    # integrality: entries with a_j==0 must be integral; entries with a_j=+-1 force t = -c0_j mod 1
    if any(c0[j].denominator!=1 for j in range(49) if a[j]==0): return c0,lo,hi,[]
    j1=next(j for j in range(49) if abs(a[j])==1)
    t0=-c0[j1]*a[j1]; t0=t0-(t0.numerator//t0.denominator)   # t ≡ t0 mod 1
    sols=[]
    if lo is None or hi is None or lo>hi: return c0,lo,hi,[]
    t=t0+((lo-t0).__ceil__())
    while t<=hi:
        c=[c0[j]+t*a[j] for j in range(49)]
        if all(x.denominator==1 and x>=0 for x in c): sols.append([int(x) for x in c])
        t+=1
    return c0,lo,hi,sols
c0,lo,hi,s=all_reps(D['alpha'],13)
print("alpha: t-range [%s, %s], nonneg integer reps: %d"%(lo,hi,len(s)))
print("  c0 denominators:",sorted(set(x.denominator for x in c0)),"; entries with a_j=0 that are non-integral:",sum(1 for j in range(49) if a[j]==0 and c0[j].denominator!=1))
# brute double-check: scan t over (1/2)Z in range too (independent of integrality shortcut)
cnt=0; t=(lo*2).__ceil__()/F(2) if lo is not None else None
while t<=hi:
    c=[c0[j]+t*a[j] for j in range(49)]
    if all(x.denominator==1 and x>=0 for x in c): cnt+=1
    t+=F(1,2)
print("  scan of t in (1/2)Z over range: integer reps",cnt, " (any integer c has t in (1/2)Z? a has entries ±1 and c0 in (1/2)Z:", all(x.denominator in (1,2) for x in c0),")")
# positive controls: random sums of 13 tight roots must be found
random.seed(105); ok=0
for trial in range(200):
    pick=[random.randrange(49) for _ in range(13)]
    beta=[sum(V[T[j]][i] for j in pick) for i in range(48)]
    want=[pick.count(j) for j in range(49)]
    _,_,_,sols=all_reps(beta,13)
    if want in sols: ok+=1
print("positive controls found: %d/200"%ok)
# also: alpha with 14 summands: is alpha+root a 14-sum? (not needed) ; min count via levels: check alpha at level 13 only
