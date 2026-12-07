# Step 4: lattice points of facet F via triangulation T+ of the circuit + group enumeration (no Normaliz)
import json, sys, os
from fractions import Fraction as F
from math import gcd
from functools import reduce
R=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'roots.json'))); V=R['V']; T=R['T']
a=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'dep.json')))['a']
D=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','run1','counterexample.json')))
y=[F(s) for s in D['dual_y']]
L=reduce(lambda p,q:p*q//gcd(p,q),[x.denominator for x in y])
w=[int(x*L) for x in y]+[-L]; g=reduce(gcd,w); w=[x//g for x in w]   # w.(x,t)=0  <=> y.x=t
# u with w.u=1 (extended gcd)
def egcd_vec(w):
    u=[0]*len(w); cur=0; coeffs=[]
    # iterative: maintain g=sum u_i w_i
    gg=0
    for i,x in enumerate(w):
        if x==0: continue
        if gg==0: gg=x; u=[0]*len(w); u[i]=1; continue
        # find s,t with s*gg+t*x=gcd
        a0,b0=gg,x; s0,s1,t0,t1=1,0,0,1
        while b0: q=a0//b0; a0,b0=b0,a0-q*b0; s0,s1=s1,s0-q*s1; t0,t1=t1,t0-q*t1
        u=[s0*c for c in u]; u[i]+=t0; gg=a0
    if gg<0: u=[-c for c in u]; gg=-gg
    return gg,u
gg,u=egcd_vec(w); assert gg==1 and sum(p*q for p,q in zip(w,u))==1
cols=[V[k]+[1] for k in T]
for c in cols: assert sum(p*q for p,q in zip(w,c))==0
def inverse(Mx):
    n=len(Mx); A=[[F(x) for x in r]+[F(int(i==j)) for j in range(n)] for i,r in enumerate(Mx)]; det=F(1)
    for c in range(n):
        p=next(i for i in range(c,n) if A[i][c]!=0)
        if p!=c: A[c],A[p]=A[p],A[c]; det=-det
        pv=A[c][c]; det*=pv; A[c]=[x/pv for x in A[c]]
        for i in range(n):
            if i!=c and A[i][c]!=0:
                f=A[i][c]; A[i]=[x-f*z for x,z in zip(A[i],A[c])]
    return det,[r[n:] for r in A]
frac=lambda x: x-(x.numerator//x.denominator)
total_extra=[]
for drop in [i for i in range(49) if a[i]>0]:
    idx=[i for i in range(49) if i!=drop]
    Bu=[[cols[j][r] for j in idx]+[u[r]] for r in range(49)]   # 49x49, columns = simplex vertices + u
    det,inv=inverse(Bu)
    n=abs(det); 
    gens=[tuple(frac(inv[r][col]) for r in range(48)) for col in range(49)]
    gens=list({gv for gv in gens if any(gv)})
    seen={tuple([F(0)]*48)}; frontier=list(seen)
    while frontier:
        nf=[]
        for e in frontier:
            for gv in gens:
                s=tuple(frac(p+q) for p,q in zip(e,gv))
                if s not in seen: seen.add(s); nf.append(s)
        frontier=nf
        if len(seen)>n: break
    assert len(seen)==n, (len(seen),n)
    lvl1=[e for e in seen if sum(e)==1]
    levels=sorted(set(sum(e) for e in seen))
    print(f"simplex drop root {T[drop]}: normalized vol {n}, group size {len(seen)}, box levels {levels}, non-vertex level-1 pts {len(lvl1)}")
    for e in lvl1:
        pt=[sum(e[j]*cols[idx[j]][r] for j in range(48)) for r in range(48)]
        total_extra.append(pt)
print("non-vertex lattice points in F found:", len(total_extra))
print("sum of normalized volumes = vol(F) check vs a:", sum(a[i] for i in range(49) if a[i]>0))
