"""Pump-motor set on three elastic support lines: loads and mount selection.

Same model as pump_motor_mount_tool.xlsx. The numbers are illustrative.
Units: mm, kg, N/mm. Distances are measured from support A.
"""
from dataclasses import dataclass
from itertools import product
from math import pi, sqrt

G = 9.81  # m/s2


@dataclass(frozen=True)
class Mount:
    name: str
    min_kg: float
    max_kg: float
    k: float      # vertical stiffness, N/mm per mount
    cost: float   # relative cost, not a price


# Made-up catalogue. Replace with data from a real supplier data sheet.
CATALOGUE = [
    Mount("VM-030", 14, 30, 49, 1.0),
    Mount("VM-050", 23, 50, 82, 1.2),
    Mount("VM-080", 36, 80, 131, 1.5),
    Mount("VM-120", 54, 120, 196, 1.9),
    Mount("VM-180", 81, 180, 294, 2.5),
    Mount("VM-270", 122, 270, 441, 3.3),
    Mount("VM-400", 180, 400, 654, 4.4),
    Mount("VM-600", 270, 600, 981, 6.0),
]

# name, mass [kg], distance of centre of gravity from A [mm]
COMPONENTS = [
    ("Motor", 400, 210),
    ("Bell housing", 60, 560),
    ("Coupling", 12, 600),
    ("Pump 1", 110, 800),
    ("Pump 2", 70, 1050),
]
SUPPORT_X = (0, 420, 900)    # A, B, C [mm]
SUPPORT_N = (2, 2, 1)        # mounts per support line
SPEED_RPM = 1500
DAMPING = 0.05
MIN_ISOLATION = 0.80
MAX_TILT = 2.0               # mm/m
MAX_LOAD_SHARE = 0.90        # of a mount's maximum load


def reactions(components, xs, ks):
    """Total load [kg] per support line, deflection at A [mm], slope [rad].

    Rigid body on linear springs: deflection at x is y0 + slope * x.
    Vertical force and moment balance give two equations for y0 and slope.
    """
    w = sum(m for _, m, _ in components) * G
    mom = sum(m * x for _, m, x in components) * G
    s0 = sum(ks)
    s1 = sum(k * x for k, x in zip(ks, xs))
    s2 = sum(k * x * x for k, x in zip(ks, xs))
    det = s0 * s2 - s1 * s1
    if det <= 0:
        raise ValueError("At least two separate supports need stiffness")
    y0 = (w * s2 - mom * s1) / det
    slope = (mom * s0 - w * s1) / det
    return [k * (y0 + slope * x) / G for k, x in zip(ks, xs)], y0, slope


def isolation(deflection_mm, rpm=SPEED_RPM, zeta=DAMPING):
    """Share of the vibratory force at running speed that is not transmitted."""
    if deflection_mm <= 0:
        return 0.0
    fn = sqrt(G * 1000 / deflection_mm) / (2 * pi)
    r = rpm / 60 / fn
    c = (2 * zeta * r) ** 2
    return 1 - sqrt((1 + c) / ((1 - r * r) ** 2 + c))


def evaluate(mounts, components=COMPONENTS, xs=SUPPORT_X, ns=SUPPORT_N):
    loads, y0, slope = reactions(components, xs, [n * m.k for n, m in zip(ns, mounts)])
    per_mount = [load / n for load, n in zip(loads, ns)]
    iso = isolation(min(y0 + slope * x for x in xs))
    tilt = abs(slope) * 1000
    ok = (all(m.min_kg <= p <= m.max_kg * MAX_LOAD_SHARE for m, p in zip(mounts, per_mount))
          and iso >= MIN_ISOLATION and tilt <= MAX_TILT)
    return dict(mounts=[m.name for m in mounts], per_mount=per_mount, isolation=iso,
                tilt=tilt, cost=sum(n * m.cost for n, m in zip(ns, mounts)), ok=ok)


def select(**kw):
    """All valid combinations, cheapest first, then least tilt."""
    results = (evaluate(c, **kw) for c in product(CATALOGUE, repeat=3))
    return sorted((r for r in results if r["ok"]), key=lambda r: (round(r["cost"], 6), r["tilt"]))


if __name__ == "__main__":
    valid = select()
    print(f"{len(valid)} valid of {len(CATALOGUE) ** 3} combinations")
    for r in valid[:5]:
        loads = ", ".join(f"{p:.1f}" for p in r["per_mount"])
        print(f"{' / '.join(r['mounts'])}  load per mount [kg]: {loads}  "
              f"isolation {r['isolation']:.1%}  tilt {r['tilt']:.2f} mm/m  cost {r['cost']:.1f}")
