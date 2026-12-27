"""Exact fixed-length path distribution vs two-way shooting. Python >= 3.9."""
from itertools import product
from math import sqrt
from random import Random
from collections import Counter

# Reversible discrete chain, rho=(1/3, 1/3, 1/3).
P = ((.8,.2,0.),(.2,.6,.2),(0.,.2,.8))
rng = Random(2026)

def path_mass(path):
    mass=1/3
    for a,b in zip(path,path[1:]):
        mass*=P[a][b]
    return mass

def exact():
    w={}
    for inner in product(range(3),repeat=3):
        path=(0,*inner,2)
        if path_mass(path)>0:
            w[path]=path_mass(path)
    z=sum(w.values())
    return {p:a/z for p,a in w.items()}

def walk(x,n):
    out=[]
    for _ in range(n):
        x=rng.choices(range(3),P[x])[0]
        out.append(x)
    return out

def sample(n=100000,blocks=50):
    current=(0,0,1,2,2)
    counts=[Counter() for _ in range(blocks)]
    accepted=0
    for k in range(n):
        j=rng.randrange(1,4)
        x=current[j]
        # Here and only here the reverse kernel equals P.
        trial=tuple(walk(x,j)[::-1]+[x]+walk(x,4-j))
        if trial[0]==0 and trial[-1]==2:
            current=trial
            accepted+=1
        # Include stays after rejection.
        counts[k*blocks//n][current]+=1
    total=sum(counts,Counter())
    freq={x:a/n for x,a in total.items()}
    # Neighbouring trials are correlated. Blocks of 2000 trials are not.
    error={x:sqrt(sum((c[x]*blocks/n-f)**2 for c in counts)/blocks/(blocks-1)) for x,f in freq.items()}
    return freq,error,accepted/n

def wilson(b,n,z=1.95996398454):
    p=b/n
    m=p+z*z/(2*n)
    half=z*sqrt(p*(1-p)/n+z*z/(4*n*n))
    return ((m-half)/(1+z*z/n),(m+half)/(1+z*z/n))

if __name__=="__main__":
    ref=exact()
    seen,err,acc=sample()
    tv=sum(abs(seen.get(x,0.)-p) for x,p in ref.items())/2
    print("path       exact      TPS      error   effective samples")
    for x,p in ref.items():
        print("".join(map(str,x)),f"{p:10.5f} {seen.get(x,0.):10.5f} {err[x]:9.5f} {p*(1-p)/err[x]**2:9.0f}")
    print("acceptance",round(acc,4),"TV",round(tv,5))
    print("Wilson 10/20, 100/200",wilson(10,20),wilson(100,200))
    assert tv<.035 and set(seen)<=set(ref)
