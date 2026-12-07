import json, os
from fractions import Fraction as F
R=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'roots.json'))); V=R['V']; T=R['T']
D=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','run1','counterexample.json'))); alpha=D['alpha']
cols=[V[k]+[1] for k in T]   # 49 vectors in Z^49
def nullspace(rows, ncols):
    A=[[F(x) for x in r] for r in rows]; piv=[]; r=0
    for c in range(ncols):
        p=next((i for i in range(r,len(A)) if A[i][c]!=0),None)
        if p is None: continue
        A[r],A[p]=A[p],A[r]; pv=A[r][c]; A[r]=[x/pv for x in A[r]]
        for i in range(len(A)):
            if i!=r and A[i][c]!=0:
                f=A[i][c]; A[i]=[a-f*b for a,b in zip(A[i],A[r])]
        piv.append(c); r+=1
    free=[c for c in range(ncols) if c not in piv]
    basis=[]
    for fc in free:
        v=[F(0)]*ncols; v[fc]=F(1)
        for i,pc in enumerate(piv): v[pc]=-A[i][fc]
        basis.append(v)
    return len(piv), basis
# matrix rows = coordinates, columns = tight roots
rows=[[cols[j][i] for j in range(49)] for i in range(49)]
rk,ker=nullspace(rows,49)
print("rank of tight (v,1):",rk," affine dependencies:",len(ker))
from math import lcm, gcd
from functools import reduce
a=ker[0]; L=reduce(lcm,[x.denominator for x in a]); a=[int(x*L) for x in a]; g=reduce(gcd,a); a=[x//g for x in a]
print("primitive affine dependency a:", a)
print("support+:",[T[i] for i in range(49) if a[i]>0]," support-:",[T[i] for i in range(49) if a[i]<0], " zeros:",sum(1 for x in a if x==0))
json.dump({'a':a},open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'dep.json'),'w'))
