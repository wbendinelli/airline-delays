import sympy as sp

from airline_delays.theory import extensions as x
from airline_delays.theory import unified as u

nash = x.simultaneous_fringe()
b = u.beta + u.theta
F = nash["F_gap"]
fringe = sp.factor(sp.simplify(x.E / b * (u.M - x.z - b * F)))
print("fringe flights, any E:", fringe)
print("fringe flights, E to infinity:", sp.factor(sp.limit(fringe, x.E, sp.oo)))
print("zero at z =", sp.solve(sp.numer(sp.together(fringe)), x.z))
point = {u.M: 1, u.beta: sp.Rational(1, 2), u.theta: sp.Rational(1, 2), x.m: 3}
for gap in (sp.Rational(1, 5), sp.Rational(1, 4), sp.Rational(3, 10)):
    at = {**point, x.z: gap}
    print(
        f"m = 3, M = 1, z = {gap}: fringe flights in the limit = {sp.limit(fringe.subs(at), x.E, sp.oo)},"
        f" dominant share in total = {sp.limit((3 * nash['share_gap']).subs(at), x.E, sp.oo)}"
    )
row = next(r for r in x.verify() if r["id"] == "X1-pinned")
print(row["statement"])
