# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.6.0", "scipy==1.18.1", "sympy==1.14.0"]
# ///
"""Optimize both balanced moments and their first derivatives for a six-letter sampler."""
import itertools as it
import json
from pathlib import Path
import numpy as np
from scipy.linalg import qr
from scipy.optimize import linprog
import sympy as s

def cube():
    for p in it.permutations(range(3)):
        for sign in it.product([1,-1],repeat=3):
            if round(np.linalg.det(np.eye(3)[list(p)])) * np.prod(sign)!=1:
                continue
            yield tuple(2*p[j]+int(sign[j]!=x) for j in range(3) for x in [1,-1])
rot = np.array(list(cube()))
eye=np.eye(3,dtype=np.int64)
X=np.array([np.cross(eye,e) for e in eye])
def gates(c,sine,den):
    assert c*c+sine*sine == den*den
    return np.array([c*eye+(den-c)*np.outer(e,e)+sine*t*x for e,x in zip(eye,X) for t in [1,-1]])
def feature(words,V,slots):
    # rows are grouped by orbit, including repeated elements.
    w=rot[:,np.array(words,dtype=int)].transpose(1,0,2).reshape(-1,len(words[0])) if words[0] else np.empty((24,0))
    N=len(w);R=np.broadcast_to(eye,(N,3,3)).copy()
    H=np.zeros((3*slots,N,3,3),dtype=np.int64)
    for k in range(w.shape[1]):
        g=w[:,k]
        R=V[g]@R
        H=V[g]@H
        j=3*(k%slots)
        H[j:j+3,g==0]+=X[:,None]@R[g==0]
    U=R.reshape(-1,24,9)
    W=H.reshape(3*slots,-1,24,9)
    M=U.transpose(0,2,1)@U
    D=W.transpose(0,1,3,2)@U
    D=D+D.transpose(0,1,3,2)
    return np.vstack([M.reshape(-1,81).T,D.transpose(0,3,2,1).reshape(243*slots,-1)])
def catalog(n,reduced=False):
    rep=[];seen=set()
    for w in it.product(range(6),repeat=n):
        if w in seen or (reduced and any(i==(j^1) for i,j in zip(w,w[1:]))):continue
        seen.update(tuple(t) for t in rot[:,list(w)].tolist())
        rep.append(w)
    return rep
def data(N,reduced=False,angle=(-3,4,5),slots=1):
    V=gates(*angle);den=angle[-1]
    assert 24*den**(2*N)*(N+1)*3<2**63
    words=[];groups=[]
    for n in range(N+1):
        rep=catalog(n,reduced);words+=rep
        groups += [feature(rep[i:i+200],V,slots)*den**(2*(N-n)) for i in range(0,len(rep),200)]
    B=np.hstack(groups)
    k=24*den**(2*N)
    A=np.vstack([np.full(B.shape[1],k),B])
    b=np.array([k]+list((k//3*np.eye(9,dtype=np.int64)).ravel())+[0]*243*slots)
    return words,A,b,k
def solve(N,reduced=False,angle=(-3,4,5),objective="mean",dynamic=False):
    words,A,b,k=data(N,reduced,angle,N if dynamic else 1)
    _,R,piv=qr(A.T/k,mode="economic",pivoting=True)
    rows=piv[:np.linalg.matrix_rank(R,tol=1e-9)]
    print(N,reduced,angle,objective,'size',len(words),'rank',len(rows),end=' ')
    c=np.array([len(w) if objective=="mean" else int(len(w)==N) for w in words])
    res=linprog(c,A_eq=A[rows]/k,b_eq=b[rows]/k,method='highs')
    if not res.success or np.max(np.abs(A@res.x/k-b/k))>1e-8:
        print('failed')
        return
    support=np.where(res.x>1e-9)[0]
    tight=list(np.where(np.abs(res.lower.marginals)<1e-8)[0])
    print('support',len(support),'tight',len(tight),'mean',res.fun,end=' ')
    # Select a nonsingular basis from active columns. Optimal dual prices
    # for those columns use no floating-point data.
    rr=qr(A[rows,:][:,tight]/k,mode='economic',pivoting=True)[2]
    J=[tight[j] for j in rr[:len(rows)]]
    W=s.Matrix(A[rows,:][:,J].tolist())
    if W.det()==0:
        # Degenerate dual. Use the nonzero rows of the floating solution
        # to choose a rational interpolation set.
        pos=np.where(np.abs(res.eqlin.marginals)>1e-8)[0]
        rr=qr(A[rows[pos],:][:,tight]/k,mode='economic',pivoting=True)[2]
        J=[tight[j] for j in rr[:len(pos)]]
        Y=s.Matrix([c[J].tolist()])*s.Matrix(A[rows[pos],:][:,J].tolist()).inv()
        y=s.zeros(1,len(rows))
        for i,v in zip(pos,Y): y[0,i]=v
    else:
        y=s.Matrix([c[J].tolist()])*W.inv()
    cost=(y*s.Matrix(b[rows].tolist()))[0]
    slack=s.Matrix([c.tolist()])-y*s.Matrix(A[rows].tolist())
    assert min(slack)>=0
    # Active basis might not uniquely choose a nonnegative sampler.
    block=A[rows,:][:,support]
    rr=qr(block.T/k,mode='economic',pivoting=True)[2]
    sub=rr[:len(support)]
    ws=s.Matrix(block[sub,:].tolist()).inv()*s.Matrix(b[rows][sub].tolist())
    assert min(ws)>0
    assert s.Matrix(A[:,support].tolist())*ws==s.Matrix(b.tolist())
    assert (s.Matrix([c[support].tolist()])*ws)[0]==cost
    print(cost)
    return dict(dynamic=dynamic,depth=N,reduced=reduced,angle=angle,objective=objective,cost=str(cost),
                weights={''.join(map(str,words[i])):str(weight) for i,weight in zip(support,ws)},
                dual={int(row):str(v) for row,v in zip(rows,y) if v})
if __name__=='__main__':
    cert={}
    for tag,a in [('V',(-3,4,5)),('C',(0,1,1))]:
        for N,r,j in [(4,False,'mean'),(4,True,'mean'),(4,False,'mass'),(5,False,'mean')]:
            q=solve(N,r,a,j)
            if q:cert[f'{tag}{N}{"r" if r else ""}{j}']=q
        N=5 if tag=='V' else 4
        for j in (['mass','mean'] if N==5 else ['mean']):
            q=solve(N,False,a,j,dynamic=True)
            if q:cert[f'{tag}{N}slot{j}']=q
    Path('certificates.json').write_text(json.dumps(cert,indent=2)+'\n')
