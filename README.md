# Pump-motor mount selection tool

Calculates the loads on the vibration mounts of a pump-motor set and finds the cheapest mounts that meet the load, isolation and tilt limits. It comes as an Excel workbook and as a small Python script that gives the same results.

**Independent re-implementation of a type of calculation I worked on professionally. No employer data.** All masses, dimensions, mounts and costs are made up.

Developed with AI assistance, based on a type of problem I worked on as a design engineer.

![Pump-motor set on three support lines](diagram.svg)

## The problem

The set stands on three support lines: two under the motor (A, B) and one under the pump (C). Force and moment balance give only two independent equations for three unknown loads, so statics alone cannot solve it. The missing information is the stiffness of the mounts.

## The method

The set is treated as a rigid body on linear springs. Deflection at distance `x` from A is `y = y0 + slope * x`.

```
S0*y0 + S1*slope = W      S0 = sum(k)
S1*y0 + S2*slope = M      S1 = sum(k*x),  S2 = sum(k*x^2)
load on a support = k * (y0 + slope*x)
```

`W` is the total weight and `M` its moment about A. Isolation comes from the transmissibility of a damped one-mass system at motor speed, using the smallest static deflection.

The tool calculates all 512 combinations of 8 mounts on 3 support lines, removes those that break a limit, and picks the cheapest.

## Example result

652 kg set, 1500 rpm, mounts used to at most 90% of their rating:

| Support | Mount | Load per mount |
|---|---|---|
| A (2 mounts) | VM-050 | 43.4 kg |
| B (2 mounts) | VM-270 | 231.6 kg |
| C (1 mount) | VM-120 | 102.0 kg |

Isolation 91.0%, tilt 0.10 mm/m. 28 of the 512 combinations are valid.

## Use

**Excel:** open `pump_motor_mount_tool.xlsx` and edit the yellow cells on `Calculator` and `Mounts`. There are no macros.

**Python 3.8+:**

```
python mount_solver.py
pip install pytest && pytest
```

The tests cover force and moment balance, a two-support case solved by hand, a symmetric case, and the isolation formula.

## Limits

Not included: rocking and sideways vibration, motor torque reaction, pipe forces, flexible base frames, start-up resonance, different mounting heights and non-linear rubber stiffness. This is an example project, not a tool for real design without supplier data and an engineer's check.
