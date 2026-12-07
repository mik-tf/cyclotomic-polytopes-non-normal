\\ Second-system check of the C_105 non-normality certificate (PARI/GP language).
\\ Run: read("cert_data.gp"); read("verify.gp")
M=105; Phi=polcyclo(M); n=poldegree(Phi);
print("deg Phi_105 = ",n,"  (expect 48): ",n==48);
\\ root k = x^k mod Phi as coefficient vector in the power basis 1..x^47
vec(k)=my(p=lift(Mod(x,Phi)^k)); vector(48,i,polcoeff(p,i-1));
alpha=alpha~; y=ydual~;
\\ also check the generator really has order 105 and Phi irreducible
print("Phi irreducible: ",polisirreducible(Phi),"  x^105=1 mod Phi: ",Mod(x,Phi)^M==1);
\\ y(root_k) for all k=0..104
vals=vector(M,k,vec(k-1)*y);
mx=vecmax(vals); tight=[k-1|k<-[1..M],vals[k]==1];
print("max y(root) = ",mx,"  (<=1: ",mx<=1,")");
print("#tight = ",#tight,"  (49: ",#tight==49,")  equals claimed T: ",tight==T);
print("y(alpha) = ",alpha~*y,"  (13: ",alpha~*y==13,")");
\\ alpha = sum lambda_i root_i, lambda>=0, sum = 13
lam=lamS~; Sset=Ssimp;
comb=sum(i=1,#Sset,lam[i]*vec(Sset[i])~);
print("sum lambda = ",sum(i=1,#lam,lam[i]),"  lambda>=0: ",vecmin(lam)>=0,"  alpha = sum lambda root: ",comb==alpha);
print("support of lambda inside tight set: ",setminus(Set([Sset[i]|i<-[1..#Sset],lam[i]!=0]),Set(tight))==[]);
\\ affine relation among the 49 tight roots: columns (root;1)
A=matrix(49,49,i,j, if(i<=48,vec(tight[j])[i],1));
print("rank of tight (v,1) matrix = ",matrank(A),"  kernel dim = ",49-matrank(A));
a=arel~;
print("a in kernel: ",A*a==0,"  sum a = ",sum(i=1,49,a[i]),"  a primitive (gcd 1): ",gcd(a)==1);
K=matker(A); print("kernel is spanned by a: ",#K==1 && matrank(concat(K,a))==1);
\\ particular solution and the t-range
b=concat(alpha,[13]~);
c0=matinverseimage(A,b);
print("A*c0 = (alpha,13): ",A*c0==b);
lo=vecmax([-c0[j]/a[j]|j<-[1..49],a[j]>0]);
hi=vecmin([-c0[j]/a[j]|j<-[1..49],a[j]<0]);
fixok=vecmin([c0[j]|j<-[1..49],a[j]==0])>=0;
print("c0 + t a >= 0 requires ",lo," <= t <= ",hi,"   (a_j=0 entries nonneg: ",fixok,")");
print("forces t = 1/2: ",lo==1/2 && hi==1/2 && fixok);
c=c0+a/2;
print("unique nonneg rep c = c0 + a/2 >= 0: ",vecmin(c)>=0,"   entries in {0,1/2,1,..}: denominators ",Set(apply(denominator,c)));
print("c is integral: ",denominator(content(c))==1,"   (NOT integral => alpha not a sum of 13 tight roots)");
\\ every integral rep would need t in Z+t0; with t forced to 1/2 none is integral:
print("integral rep exists: ",denominator(content(c))==1);
