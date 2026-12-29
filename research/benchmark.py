# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy==2.6.0","scipy==1.18.1","matplotlib==3.10.8"]
# ///
"""Physical spinor check, comparison controls, and figure. No Bloch linear program."""
import os
for key in ("OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","VECLIB_MAXIMUM_THREADS","OMP_NUM_THREADS"):
    os.environ[key]="1"
from pathlib import Path
from fractions import Fraction
from collections import defaultdict
import csv, json, math
import itertools as it
import numpy as np
from scipy.spatial.transform import Rotation
from matplotlib import use
use("Agg")
import matplotlib.pyplot as plt
from verify import orb
base=Path(__file__).parent
cert=json.loads((base/"certificates.json").read_text())

def expand(name):
    ans={}
    for s,w in cert[name]["weights"].items():
        S=orb(tuple(map(int,s)))
        for t in S:ans[t]=float(Fraction(w))/len(S)
    return ans
def shorten(t):
    p=[]
    for letter in t:
        if p and p[-1]==letter^1:p.pop()
        else:p.append(letter)
    return tuple(p)
def reduce(hist):
    d=defaultdict(float)
    for w,x in hist.items():d[shorten(w)]+=x
    return d
def twice(hist,second=None):
    d=defaultdict(float)
    for w,x in hist.items():
        for u,y in (hist if second is None else second).items():d[w+u]+=x*y
    return d
def ordinary(letter):
    h={}
    if letter=='V':
        for n,m in enumerate((2418,15395,18750,78125)):
            S=[t for t in it.product(range(6),repeat=n) if shorten(t)==t]
            for w in S:h[w]=m/(114688*len(S))
    else:
        V=Rotation.from_rotvec(np.repeat(np.eye(3),2,axis=0)*(np.array([1,-1]*3)[:,None]*np.pi/2)).as_matrix().round().astype(int)
        seen=set()
        for n in range(4):
            for w in it.product(range(6),repeat=n):
                R=np.eye(3,dtype=int)
                for i in w:R=V[i]@R
                if tuple(R.flat) not in seen:
                    seen.add(tuple(R.flat));h[w]=1/24
        assert len(h)==24
    assert abs(sum(h.values())-1)<1e-10
    return h
def compact(g,fixed):
    if g=='C':
        data=[((0,1) if fixed else (),1),((0,0),3),((0,2),8)]
    elif fixed:
        data=[((0,0,2),6499),((0,2,0),7701),((0,2,1),3576),((0,2,4),6800)]
    else:
        data=[((),929),((0,),2945),((0,2),5575),((0,2,5),4375)]
    return {w:p/(sum(v for _,v in data)*len(orb(t))) for t,p in data for w in orb(t)}
pauli=np.array([[[0,1],[1,0]],[[0,-1j],[1j,0]],[[1,0],[0,-1]]])
def rotations(axes,angles):
    return np.cos(angles[...,None,None]/2)*np.eye(2)-1j*np.sin(angles[...,None,None]/2)*np.einsum("...d,dij->...ij",axes,pauli)
def ideal(a):
    return rotations(np.repeat(np.eye(3),2,axis=0),np.array([1,-1]*3)*np.arccos(-.6 if a=='V' else 0))
# Twirl operator on two copies of a qubit. Invariant subspace spanned by identity and swap.
T=np.stack((np.eye(4).ravel(),np.eye(4)[[0,2,1,3]].ravel()),axis=1)
target=T@np.linalg.inv(T.T@T)@T.T
def pack(h):
    width=max(map(len,h)); w=np.full((len(h),width),6,dtype=int)
    for i,s in enumerate(h):w[i,:len(s)]=s
    p=np.array(list(h.values()))
    return w,p
def score(words,V,axes,e):
    U=np.zeros((6,7,2,2),complex)
    U[:,:6]=rotations(axes,np.full(axes.shape[:2],e))@V
    U[:,6]=np.eye(2)
    W,p=words
    M=np.broadcast_to(np.eye(2),(len(p),2,2))
    for k in range(W.shape[1]):M=U[k,W[:,k]]@M
    K=np.einsum("bij,bkl->bikjl",M,M).reshape(len(p),4,4)
    A=((K.reshape(-1,16).T*p)@K.reshape(-1,16).conj()).reshape(4,4,4,4).transpose(0,2,1,3).reshape(16,16)
    return np.linalg.norm(A-target)
def main():
    probes=[]
    for i in range(8):
        r=np.random.default_rng(129169+i).normal(size=(6,6,3))
        r/=np.linalg.norm(r,axis=-1,keepdims=True)
        probes.append((np.broadcast_to(r[0],r.shape),r))
    rows=[]
    for g in "VC":
        V=ideal(g);single=ordinary(g);double=twice(single)
        robust=expand(g+'4mean')
        for name,h in [("ordinary",single),("two draws",double),("two reduced",reduce(double)),("compact",compact(g,False)),("compact pair",twice(compact(g,False))),
                       ("fixed+short",twice(compact(g,True),compact(g,False))),("optimized",robust),
                       ("auto-cancel",reduce(robust)),("reduced fit",expand(g+'4rmean')),("slot fit",expand(g+('5' if g=='V' else '4')+'slotmean'))]:
            x=pack(h)
            avg=sum(len(w)*v for w,v in h.items())
            peak=x[0].shape[1]
            err=score(x,V,probes[0][0],0.)
            assert err<1e-11,err
            stats=[g,name,len(h),peak,avg,err]
            for j in [0,1]:
                vals=[]
                for e in [.02,.01,.005,.0025,.00125]:
                    y=np.array([score(x,V,r[j],e) for r in probes])
                    rows.append([g,name,len(h),peak,avg,err,['static','slot'][j],e,np.median(y),np.min(y),np.max(y)])
                    vals.append(np.median(y))
                stats.extend([vals[1],np.log2(vals[-2]/vals[-1])])
            print('%s %-12s %5d %d %.5f %.2e static %.3e (%.3f) slot %.3e (%.3f)'%tuple(stats),flush=True)
    with (base/'measurements.csv').open('w') as f:
        wr=csv.writer(f)
        wr.writerow(['alphabet','sampler','support','max_length','mean_length','ideal_residual','mode','eps','median','min','max'])
        wr.writerows(rows)
    draw(rows)
def draw(rows):
    plt.rcParams.update({'font.family':'STIXGeneral','font.size':10.5,'pdf.fonttype':42,'axes.spines.right':False,'axes.spines.top':False})
    fig,axes=plt.subplots(1,2,figsize=(6.6,2.58),layout='constrained',sharey=True)
    for ax,mode,title in zip(axes,['static','slot'],['(a) Fixed error per label','(b) Error varies by position']):
        ax.set_title(title,loc="left")
        ax.grid(True,alpha=.2)
        for tag,name,color,m in [('ordinary','Ordinary design','#6a7688','s'),('optimized','Static optimum','#b14a1b','^'),('slot fit','Slot optimum','#007777','o')]:
            a=np.array([z[7:9] for z in rows if z[0]=='V' and z[1]==tag and z[6]==mode])
            ax.loglog(a[:,0],a[:,1],color=color,label=name,marker=m,ms=4)
        ax.set_xlabel('Rotation error (rad)')
    axes[0].set_ylabel('Twirl residual')
    axes[1].legend(frameon=False,loc='lower right',fontsize=8.8)
    fig.savefig(base/'paper'/'sensitivity.pdf')
if __name__=='__main__':main()
