"""Verify the nominal single-block designs in Section 3 exactly."""
from verify import prod,orb
from fractions import Fraction as F

def verify(a,table):
    total=sum(table.values())
    cov=[[0]*9 for i in range(9)]
    avg=F()
    for rep,weight in table.items():
        avg+=F(weight*len(rep),total)
        S=orb(rep)
        den=total*len(S)*a[-1]**(2*len(rep))
        for w in S:
            R=prod(w,a)
            for i,x in enumerate(R):
                for j,y in enumerate(R):
                    cov[i][j]+=F(weight*x*y,den)
    assert all(cov[i][j]==F(i==j,3) for i in range(9) for j in range(9))
    return avg
if __name__=='__main__':
    if not __debug__:raise ValueError('run with assertions enabled')
    C,V=(0,1,1),(-3,4,5)
    first=verify(C,{(0,1):1,(0,0):3,(0,2):8})
    second=verify(C,{():1,(0,0):3,(0,2):8})
    assert first+second==F(23,6)
    print('C blocks',first,second,'combined mean',first+second)
    first=verify(V,{(0,0,2):6499,(0,2,0):7701,(0,2,1):3576,(0,2,4):6800})
    second=verify(V,{():929,(0,):2945,(0,2):5575,(0,2,5):4375})
    print('V blocks',first,second,'combined mean',first+second)
