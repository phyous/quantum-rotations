"""Sample nominal words using integer arithmetic. The seed is for reproducibility."""
import argparse
import json
from fractions import Fraction
from math import lcm
from pathlib import Path
from random import Random
from verify import C
def sampler(certificate,rng):
    wt=certificate["weights"]
    ps=[Fraction(x) for x in wt.values()]
    D=lcm(*(p.denominator for p in ps))
    exact=[int(p*D) for p in ps]
    assert sum(exact)==D
    table=list(zip(wt,exact))
    while True:
        u=rng.randrange(D)
        for word,w in table:
            if u<w:
                perm=rng.choice(C)
                yield tuple(perm[int(letter)] for letter in word)
                break
            u-=w
if __name__=='__main__':
    cs=json.loads(Path(__file__).with_name('certificates.json').read_text())
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('law',choices=cs.keys())
    cli.add_argument('-n',type=int,default=10)
    cli.add_argument('--seed',type=int,default=625)
    args=cli.parse_args()
    names=('X+','X-','Y+','Y-','Z+','Z-')
    gen=sampler(cs[args.law],Random(args.seed))
    for i in range(args.n):
        word=next(gen)
        print(' '.join(names[g] for g in word) if word else '(empty)')
