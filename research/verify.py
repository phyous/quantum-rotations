"""Exact stand-alone certificate checker. Requires only Python 3.10+, assertions ON.

The checker reads rational coefficients. It regenerates the words, gates, cube
and product derivatives, and never calls the optimization code or a library.
"""
from fractions import Fraction as F
from itertools import product,permutations
from pathlib import Path
from functools import lru_cache
from math import lcm
import json
I=(1,0,0,0,1,0,0,0,1)
E=((0,0,0,0,0,-1,0,1,0),(0,0,1,0,0,0,-1,0,0),(0,-1,0,1,0,0,0,0,0))
def mm(a,b):
    return tuple(a[r]*b[c]+a[r+1]*b[c+3]+a[r+2]*b[c+6]
                 for r in (0,3,6) for c in range(3))
def gates(c,s,d):
    return [(d,0,0,0,c,-s,0,s,c),(d,0,0,0,c,s,0,-s,c),
            (c,0,s,0,d,0,-s,0,c),(c,0,-s,0,d,0,s,0,c),
            (c,-s,0,s,c,0,0,0,d),(c,s,0,-s,c,0,0,0,d)]
def group():
    # Generate proper signed permutations using images of x,y.
    for i in range(6):
        for j in range(6):
            if j//2==i//2:continue
            k=3-i//2-j//2
            rev=(j//2-i//2)%3==2
            z=2*k+(rev^(i%2)^(j%2))
            yield i,i^1,j,j^1,z,z^1
C=list(group())
assert len(set(C))==24
def orb(w):
    return {tuple(m[i] for i in w) for m in C}
def all_orbits(n,r):
    for t in range(n+1):
        for w in product(range(6),repeat=t):
            if r and any((a^1)==b for a,b in zip(w,w[1:])):continue
            o=orb(w)
            if min(o)==w:yield o
@lru_cache(None)
def prod(w,a):
    if not w:return I
    return mm(gates(*a)[w[-1]],prod(w[:-1],a))
def jet(w,a,l,slot):
    for g in E:
        # left perturbation inserted after each matching letter
        h=[mm(prod(w[p+1:],a),mm(g,prod(w[:p+1],a))) for p,t in enumerate(w) if t==l and (slot<0 or p==slot)]
        yield tuple(map(sum,zip(*h))) if h else (0,)*9
def score_word(w,cert):
    return len(w) if cert['objective']=='mean' else int(len(w)==cert["depth"])
def check(key,cert):
    a=tuple(cert['angle'])
    d=a[-1]
    n=cert['depth']
    reduced=cert['reduced']
    dyn=cert['dynamic'];slots=n if dyn else 1
    assert dyn==('slot' in key)
    assert a==((-3,4,5) if key[0]=='V' else (0,1,1))
    assert n==int(key[1]) and reduced==(key[2]=='r')
    assert cert['objective']==('mass' if key.endswith('mass') else 'mean')
    scale=24*d**(2*n)
    # Decode primal and dual. The cube action can have stabilizers.
    p={tuple(map(int,w)):F(v) for w,v in cert['weights'].items()}
    cost=F(cert['cost'])
    assert sum(p.values())==1 and min(p.values())>0
    assert sum(score_word(w,cert)*v for w,v in p.items())==cost
    y={int(k):F(v) for k,v in cert['dual'].items()}
    assert all(0<=k<82+243*slots for k in y)
    b={0:scale, **{1+10*i:scale//3 for i in range(9)}}
    assert sum(y.get(k,0)*v for k,v in b.items())==cost
    D=lcm(*(v.denominator for v in y.values()))
    y={k:int(v*D) for k,v in y.items()}
    base=[];lin=[]
    for i,Y in y.items():
        if i==0:continue
        j,t=divmod(i-1,81);u,v=divmod(t,9)
        if j==0:base.append((u,v,Y))
        else:lin.append((j-1,u,v,Y))
    probs={}
    orbits=count=0
    for o in all_orbits(n,reduced):
        count+=len(o);orbits+=1
        rep=min(o);dscale=d**(2*(n-len(rep)))
        fac=(24//len(o))*dscale
        value=scale*y.get(0,0)
        for w in o:
            if rep in p:probs[w]=p[rep]/len(o)
            R=prod(w,a)
            v0=sum(Y*R[i]*R[j] for i,j,Y in base)
            if 0 in w:
                H={3*(u%slots)+axis:h for u in (range(len(w)) if dyn else [-1])
                   if not dyn or w[u]==0 for axis,h in enumerate(jet(w,a,0,u))}
                v0+=sum(Y*(R[i]*H[t][j]+R[j]*H[t][i]) for t,i,j,Y in lin if t in H)
            value+=fac*v0
        assert value<=D*score_word(rep,cert)
        if rep in p:assert value==D*score_word(rep,cert)
    assert count==1+sum(6*(5 if reduced else 6)**(t-1) for t in range(1,n+1))
    assert sum(probs.values())==1
    # No symmetry shortcut here. Check all 18 derivative directions on the
    # original, unaveraged gates as well as the first and second moments.
    D=lcm(3,*(v.denominator for v in probs.values()))*d**(2*n)
    M1=[0]*9;M2=[0]*81
    J1=[[0]*9 for _ in range(18*slots)];J2=[[0]*81 for _ in range(18*slots)]
    for w,v in probs.items():
        R=prod(w,a)
        den=d**len(w)
        t2=int(v*D)//(den*den)
        assert t2*den*den==v*D
        for i,x in enumerate(R):
            M1[i]+=t2*den*x
            for j,z in enumerate(R):M2[i*9+j]+=t2*x*z
        for pos,l in (enumerate(w) if dyn else ((-1,u) for u in set(w))):
            for k,h in enumerate(jet(w,a,l,pos)):
                T=3*l+k+18*(pos%slots)
                for i,x in enumerate(h):
                    J1[T][i]+=t2*den*x
                    for j,z in enumerate(R):
                        J2[T][9*i+j]+=t2*(x*z+R[i]*h[j])
    assert M1==[0]*9
    assert M2==[D//3 if i==j else 0 for i in range(9) for j in range(9)]
    assert not any(map(any,J1)) and not any(map(any,J2))
    print(key,'words',count,'orbits',orbits,'support',len(probs),'mass at depth cap',float(sum(v for w,v in probs.items() if len(w)==n)),'cost',float(cost),'exactly verified')
if __name__=='__main__':
    if not __debug__:raise ValueError('run with assertions enabled')
    cs=json.loads(Path(__file__).with_name('certificates.json').read_text())
    assert set(cs)=={l+k for l in 'VC' for k in ['4mean','4rmean','4mass','5mean']}|{'C4slotmean','V5slotmean','V5slotmass'}
    for key,v in cs.items():check(key,v)
