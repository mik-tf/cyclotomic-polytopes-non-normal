# Independent exact check (Fractions/ints only). usage: verify.py hit.json [index]
# Checks: y = 1 - x is a Q-linear functional on Z[x]/Phi_m (consistent on all pqr roots), y<=1 on all roots with
# equality exactly on S, relation a sums to 0 mod Phi_m, S has exactly one relation (rank |S|-1), Lemma E divisibility.
import sys, json
from fractions import Fraction as F
from math import gcd
def pmul(a,b):
  r=[0]*(len(a)+len(b)-1)
  for i,x in enumerate(a):
    if x:
      for j,y in enumerate(b): r[i+j]+=x*y
  return r
def pdiv(a,b):
  a=a[:]; q=[0]*(len(a)-len(b)+1)
  for i in range(len(a)-len(b),-1,-1):
    c=a[i+len(b)-1]; q[i]=c
    if c:
      for j,y in enumerate(b): a[i+j]-=c*y
  assert not any(a); return q
def mobius(n):
  res=1; d=2
  while d*d<=n:
    if n%d==0:
      n//=d
      if n%d==0: return 0
      res=-res
    d+=1
  return -res if n>1 else res
def phi_poly(m):
  num=[1]; den=[1]
  for d in range(1,m+1):
    if m%d==0:
      mu=mobius(m//d)
      if mu==0: continue
      xd=[-1]+[0]*(d-1)+[1]
      if mu==1: num=pmul(num,xd)
      else: den=pmul(den,xd)
  return pdiv(num,den)
def check(h):
  p,q,r=h['p'],h['q'],h['r']; m=p*q*r
  Ph=phi_poly(m); deg=len(Ph)-1
  # x^k mod Phi, as vectors
  V=[];cur=[1]+[0]*(deg-1)
  for k in range(m):
    V.append(cur[:]); top=cur[-1]; cur=[0]+cur[:-1]
    if top:
      for j in range(deg): cur[j]-=top*Ph[j]
  cells=[(i,j,l) for i in range(p) for j in range(q) for l in range(r)]
  X={c:F(s) for c,s in zip(cells,h['x'])}
  assert len(X)==p*q*r
  ex=lambda c:(m//p*c[0]+m//q*c[1]+m//r*c[2])%m
  # P membership: line sums and x>=0
  for j in range(q):
    for l in range(r): assert sum(X[(i,j,l)] for i in range(p))==p
  for i in range(p):
    for l in range(r): assert sum(X[(i,j,l)] for j in range(q))==q
  for i in range(p):
    for j in range(q): assert sum(X[(i,j,l)] for l in range(r))==r
  assert all(v>=0 for v in X.values())
  y={ex(c):1-X[c] for c in cells}
  assert len(y)==m
  # functional on basis x^0..x^(deg-1): coefficient vector w with w_i=y(x^i); check y(x^k)=sum V[k][i] w_i
  w=[y[i] for i in range(deg)]
  for k in range(m): assert sum(V[k][i]*w[i] for i in range(deg))==y[k], 'not a functional at %d'%k
  assert all(v<=1 for v in y.values())
  tight=sorted(k for k in range(m) if y[k]==1)
  S=sorted(h['S_exps']); assert tight==S,(len(tight),len(S))
  a=dict(zip(h['S_exps'],h['a']))
  # relation
  tot=[0]*deg
  for k,c in a.items():
    for i in range(deg): tot[i]+=c*V[k][i]
  assert not any(tot),'relation not zero'
  g=0
  for c in h['a']: g=gcd(g,abs(c))
  assert g==1
  # rank of S vectors = |S|-1 (single relation)
  rows=[[F(V[k][i]) for k in S] for i in range(deg)]
  rk=0; ncol=len(S)
  for c in range(ncol):
    pv=None
    for i in range(rk,deg):
      if rows[i][c]!=0: pv=i;break
    if pv is None: continue
    rows[rk],rows[pv]=rows[pv],rows[rk]
    inv=1/rows[rk][c]; rows[rk]=[v*inv for v in rows[rk]]
    for i in range(deg):
      if i!=rk and rows[i][c]!=0:
        f=rows[i][c]; rows[i]=[u-f*v for u,v in zip(rows[i],rows[rk])]
    rk+=1
  assert rk==len(S)-1,('rank',rk,len(S))
  d=h['d']; assert d>=2 and any(c>0 and c%d==0 for c in h['a']) and any(c<0 and (-c)%d==0 for c in h['a'])
  return dict(m=m,phi=deg,tight=len(S),d=d,support=len(S),y_max=str(max(y.values())))
if __name__=='__main__':
  H=json.load(open(sys.argv[1]))
  for n,h in enumerate(H): print(n,'VERIFIED',check(h))
