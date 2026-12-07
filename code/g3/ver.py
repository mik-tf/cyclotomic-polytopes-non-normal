# Independent exact verifier of a G2 hit (Fractions/integers only). Usage: ver.py hit.json [index]
import json, sys
from fractions import Fraction as F
from math import gcd
def cyclo(m):
    # Phi_m by exact polynomial division of x^m-1 by Phi_d, d|m, d<m (integer coeff lists, low->high)
    memo={}
    def ph(n):
        if n in memo: return memo[n]
        num=[-1]+[0]*(n-1)+[1]
        for d in range(1,n):
            if n%d==0:
                num=pdiv(num,ph(d))
        memo[n]=num; return num
    return ph(m)
def pdiv(a,b):
    a=a[:]; q=[0]*(len(a)-len(b)+1)
    for i in range(len(a)-len(b),-1,-1):
        c=a[i+len(b)-1]//b[-1]; q[i]=c
        for j,bj in enumerate(b): a[i+j]-=c*bj
    assert all(v==0 for v in a[:len(b)-1]) and all(v==0 for v in a), "not exact"
    return q
def powers(m):
    P=cyclo(m); phi=len(P)-1
    rows=[]; cur=[1]+[0]*(phi-1)
    for k in range(m):
        rows.append(cur[:])
        # multiply by x mod P (monic)
        top=cur[-1]; cur=[0]+cur[:-1]
        if top: cur=[cur[i]-top*P[i] for i in range(phi)]
    return rows,phi
def rank(vecs):
    M=[[F(v) for v in r] for r in vecs]; rk=0; ncol=len(M[0]) if M else 0
    for c in range(ncol):
        piv=next((i for i in range(rk,len(M)) if M[i][c]!=0),None)
        if piv is None: continue
        M[rk],M[piv]=M[piv],M[rk]
        for i in range(len(M)):
            if i!=rk and M[i][c]!=0:
                f=M[i][c]/M[rk][c]; M[i]=[a-f*b for a,b in zip(M[i],M[rk])]
        rk+=1
    return rk
def solve_functional(rows,phi,vals):
    # find w in Q^phi with rows[k].w = vals[k] for all k (exact); return w or None
    A=[[F(v) for v in r]+[F(b)] for r,b in zip(rows,vals)]
    n=phi; rk=0; pivs=[]
    for c in range(n):
        piv=next((i for i in range(rk,len(A)) if A[i][c]!=0),None)
        if piv is None: continue
        A[rk],A[piv]=A[piv],A[rk]
        inv=1/A[rk][c]; A[rk]=[a*inv for a in A[rk]]
        for i in range(len(A)):
            if i!=rk and A[i][c]!=0:
                f=A[i][c]; A[i]=[a-f*b for a,b in zip(A[i],A[rk])]
        pivs.append(c); rk+=1
    if any(all(v==0 for v in r[:n]) and r[n]!=0 for r in A): return None
    w=[F(0)]*n
    for i,c in enumerate(pivs): w[c]=A[i][n]
    return w
def check(h,m=None):
    p,q,r=h['p'],h['q'],h['r']; m=p*q*r
    rows,phi=powers(m)
    cell=lambda i,j,l:((m//p)*i+(m//q)*j+(m//r)*l)%m
    x=[F(s) for s in h['x']]; assert len(x)==m
    # y on roots: index order (i,j,l) lexicographic
    Y=[None]*m
    for i in range(p):
        for j in range(q):
            for l in range(r):
                Y[cell(i,j,l)]=1-x[(i*q+j)*r+l]
    w=solve_functional(rows,phi,Y)
    res={'m':m,'phi':phi,'linear_functional':w is not None}
    mx=max(Y); tight=sorted(k for k in range(m) if Y[k]==mx)
    S=sorted(h['S_exps']); res['max_y']=str(mx); res['min_y']=str(min(Y))
    res['tight_eq_support']= (tight==S) and mx==1
    a=dict(zip(h['S_exps'],h['a']))
    rel=[sum(a[k]*rows[k][c] for k in a) for c in range(phi)]
    res['relation_vanishes']=all(v==0 for v in rel)
    res['a_full_support']=all(v!=0 for v in a.values())
    g=0
    for v in a.values(): g=gcd(g,abs(v))
    res['primitive']=g==1
    res['rank_S']=rank([rows[k] for k in S]); res['|S|']=len(S)
    res['one_relation']=res['rank_S']==len(S)-1
    d=h['d']
    res['d']=d; res['d_pos']=any(v>0 and v%d==0 for v in a.values()); res['d_neg']=any(v<0 and (-v)%d==0 for v in a.values())
    lam={k:F(v%d,d) for k,v in a.items()}; hgt=sum(lam.values()); res['h']=str(hgt)
    # alpha integral: sum lam_k x^k has integer coords?
    al=[sum(lam[k]*rows[k][c] for k in a) for c in range(phi)]
    res['alpha_integral']=all(v.denominator==1 for v in al)
    res['y_alpha']=str(sum(lam[k]*Y[k] for k in a))
    # fiber: c=lam+s*a >=0 -> s interval
    lo=max([-lam[k]/v for k,v in a.items() if v>0],default=None); hi=min([-lam[k]/v for k,v in a.items() if v<0],default=None)
    res['s_interval']=(str(lo),str(hi)); res['fiber_only_lambda']=(lo==0 and hi==0)
    res['lambda_nonintegral']=any(v.denominator!=1 for v in lam.values())
    return res
if __name__=='__main__':
    H=json.load(open(sys.argv[1])); idx=int(sys.argv[2]) if len(sys.argv)>2 else 0
    if isinstance(H,list): H=H[idx]
    print(json.dumps(check(H)))
