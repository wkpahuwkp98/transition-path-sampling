"""Two-way shooting with momenta on a two-dimensional surface, checked against plain dynamics.

Langevin motion with m = kT = 1. A is x <= -0.8 and B is x >= 0.8, eq. (4). Next to the barrier top
lies a pocket E, so a path from A to B either stops there or goes straight across.
Python >= 3.9, standard library only.
"""
from math import exp, sqrt
from random import Random

DT, FRICTION = .03, 2.
KEEP = exp(-FRICTION*DT/2)
KICK = sqrt(1-KEEP*KEEP)

def energy(x, y):
    return 4*(x*x-1)**2 + 5*y*y - 7.5*exp(-7.5*(x*x+(y-1)**2))

def force(x, y):
    w = 112.5*exp(-7.5*(x*x+(y-1)**2))
    return -x*(16*(x*x-1)+w), -10*y-w*(y-1)

def run(x, y, p, q, rng):
    """Integrate until A or B is reached. Returns the new frames only, without the starting one."""
    gauss, frames = rng.gauss, []
    fx, fy = force(x, y)
    while True:
        # half thermostat, velocity Verlet, half thermostat
        p = KEEP*p + KICK*gauss(0, 1) + .5*DT*fx
        q = KEEP*q + KICK*gauss(0, 1) + .5*DT*fy
        x, y = x+DT*p, y+DT*q
        fx, fy = force(x, y)
        p = KEEP*(p+.5*DT*fx) + KICK*gauss(0, 1)
        q = KEEP*(q+.5*DT*fy) + KICK*gauss(0, 1)
        frames.append((x, y, p, q))
        if abs(x) >= .8:
            return frames

def reverse(frames):
    """The same positions in opposite order with opposite momenta, eq. (21)."""
    return [(x, y, -p, -q) for x, y, p, q in reversed(frames)]

def two_way(x, y, rng):
    """New momenta from eq. (26), one run with (p, q), one with (-p, -q), joined in physical time."""
    p, q = rng.gauss(0, 1), rng.gauss(0, 1)
    future = run(x, y, p, q, rng)
    past = run(x, y, -p, -q, rng)
    path = reverse(past) + [(x, y, p, q)] + future
    return path if path[0][0] < 0 else reverse(path)       # a B to A path is read backwards

def connects(path):
    return path[0][0] < 0 < path[-1][0]

def describe(path):
    """Number of interior frames, and whether the path visits E."""
    return len(path)-2, max(f[1] for f in path) > .7

def tps(trials, rng, length_rule=True, keep_rejected=True):
    """Markov chain of paths. Each switch removes one ingredient of the algorithm."""
    path = two_way(0., 0., rng)
    while not connects(path):
        path = two_way(0., 0., rng)
    record, now, accepted = [], describe(path), 0
    for _ in range(trials):
        x, y = path[rng.randrange(1, len(path)-1)][:2]
        trial = two_way(x, y, rng)
        if connects(trial) and (not length_rule or rng.random() < (len(path)-2)/(len(trial)-2)):   # eq. (30)
            path, now = trial, describe(trial)
            accepted += 1
        elif not keep_rejected:
            continue
        record.append(now)
    return record, accepted/trials

def plain(count, rng):
    """Reactive pieces of one long unbiased run, last frame in A to first frame in B."""
    record, frame = [], (-1., 0., 0., 0.)
    while len(record) < count:
        new = run(*frame, rng)              # stops at the next frame inside A or B
        if frame[0] < 0 < new[-1][0]:
            record.append(describe([frame]+new))
        frame = new[-1]
    return record

def summary(record, blocks=20):
    """Share of paths through E and mean length, with errors from block averages."""
    n, out = len(record)//blocks, []
    for i in (1, 0):
        b = [sum(r[i] for r in record[k*n:(k+1)*n])/n for k in range(blocks)]
        m = sum(b)/blocks
        out += [m, sqrt(sum((v-m)**2 for v in b)/blocks/(blocks-1))]
    return out

VARIANTS = (("two-way shooting", True, True), ("without the factor m/m'", False, True),
            ("counting accepted paths only", True, False))

if __name__ == "__main__":
    row = "%-33s %.3f +- %.3f   %5.1f +- %.1f"
    print("%-33s %-17s %s" % ("", "paths through E", "interior frames"))
    ref = plain(2000, Random(1))
    print(row % ("plain dynamics, 2000 transitions", *summary(ref)))
    out = {}
    for name, a, b in VARIANTS:
        record, rate = tps(40000, Random(2026), a, b)
        out[name] = summary(record)
        print(row % (name, *out[name]), "   accepted %.2f" % rate)
    m = sum(r[0] for r in ref)
    print("plain dynamics weighted by length %.3f" % (sum(r[0]*r[1] for r in ref)/m))
    rng, n = Random(3), 4000
    pb = sum(run(0., 0., rng.gauss(0, 1), rng.gauss(0, 1), rng)[-1][0] > 0 for _ in range(n))/n
    both = sum(connects(two_way(0., 0., rng)) for _ in range(n))/n
    print("\nfrom (0, 0): pB %.2f, two-way success %.2f, eq. (43) would give %.2f" % (pb, both, 2*pb*(1-pb)))
    a, b = out["two-way shooting"], summary(ref)
    assert abs(a[0]-b[0]) < 4*sqrt(a[1]**2+b[1]**2) and abs(a[2]-b[2]) < 4*sqrt(a[3]**2+b[3]**2)
