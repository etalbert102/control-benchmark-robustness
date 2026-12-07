"""Source-fraction contrast bounds on heterogeneous q boxes plus linear restrictions.

The earlier solver is preserved. This extension uses its branch-and-bound control
and dual audit, with coordinate-specific Charnes--Cooper/McCormick constraints.
"""

import numpy as np
from scipy.optimize import linprog

from research_v1.recognition import Problem, aggregate, dual_audit


class PolyRecognition(Problem):
    def __init__(self, a, f, b, g, Y, lower, upper, A=None, rhs=None):
        if Y <= 0 or not np.isfinite(Y):
            raise ValueError("Positive finite success mass required")
        # Equivalent fractions with kappa near one keep transformed feasibility
        # errors from being amplified by hundreds of benchmark attempts.
        super().__init__(np.asarray(a) / Y, np.asarray(f) / Y, np.asarray(b) / Y, np.asarray(g) / Y, 1.0, 1.0)
        n = len(a)
        self.lower = np.broadcast_to(np.asarray(lower, float), (n,)).copy()
        self.upper = np.broadcast_to(np.asarray(upper, float), (n,)).copy()
        self.Aq = np.empty((0, n)) if A is None else np.asarray(A, float).reshape(-1, n)
        self.rhsq = np.empty(0) if rhs is None else np.asarray(rhs, float)
        if (
            np.any(self.lower < 0)
            or np.any(self.upper > 1)
            or np.any(self.lower > self.upper)
            or self.Aq.shape[0] != len(self.rhsq)
            or not all(np.all(np.isfinite(x)) for x in [self.lower, self.upper, self.Aq, self.rhsq])
        ):
            raise ValueError("Finite valid q bounds and aligned linear inequalities required")
        if len(self.rhsq):
            scale = np.maximum(np.max(np.abs(self.Aq), axis=1), np.abs(self.rhsq))
            scale[scale == 0] = 1.0
            self.Aq = self.Aq / scale[:, None]
            self.rhsq = self.rhsq / scale
        self._lp_cache = {}

    def _run(self, objective, rows, rhs, equalities, eq_rhs):
        rows, rhs, equalities, eq_rhs = map(np.asarray, [rows, rhs, equalities, eq_rhs])
        result = linprog(
            objective,
            A_ub=rows,
            b_ub=rhs,
            A_eq=equalities,
            b_eq=eq_rhs,
            bounds=[(0, None)] * len(objective),
            method="highs",
            options={"primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10},
        )
        if result.status == 2:
            return None
        if not result.success:
            raise RuntimeError(result.message)
        n = len(self.a)
        q = result.x[:n] / result.x[n]
        residual = max(
            dual_audit(result, objective, rows, rhs, equalities, eq_rhs),
            float(np.max(rows @ result.x - rhs, initial=0)),
            float(np.max(np.abs(equalities @ result.x - eq_rhs), initial=0)),
            float(np.max(self.lower - q)),
            float(np.max(q - self.upper)),
            float(np.max(self.Aq @ q - self.rhsq, initial=0)),
            0.0,
        )
        if residual > 1e-7:
            raise RuntimeError(f"General recognition LP residual {residual}")
        return result, q, residual

    def _q_constraints(self, size):
        n = len(self.a)
        rows, rhs = [], []
        for j in range(n):
            r = np.zeros(size)
            r[j] = 1
            r[n] = -self.upper[j]
            rows.append(r)
            rhs.append(0.0)
            r = np.zeros(size)
            r[j] = -1
            r[n] = self.lower[j]
            rows.append(r)
            rhs.append(0.0)
        for a, b in zip(self.Aq, self.rhsq):
            r = np.zeros(size)
            r[:n] = a
            r[n] = -b
            rows.append(r)
            rhs.append(0.0)
        return rows, rhs

    def lp(self, num, den, interval=None, sign=1):
        key = (num.tobytes(), den.tobytes(), interval, sign)
        if key in self._lp_cache:
            return self._lp_cache[key]
        n = len(self.a)
        rows, rhs = self._q_constraints(n + 1)
        if interval is not None:
            L, U = interval
            rows.extend([np.r_[L * self.g - self.b, L * self.Y], np.r_[self.b - U * self.g, -U * self.Y]])
            rhs.extend([0.0, 0.0])
        result = self._run(np.r_[sign * num, 0.0], rows, rhs, [np.r_[den, self.Y]], [1.0])
        value = (
            None
            if result is None
            else (float(num @ result[1] / (self.Y + den @ result[1])), result[1], result[2])
        )
        self._lp_cache[key] = value
        return value

    def relaxation(self, interval):
        L, U = interval
        n = len(self.a)
        products = np.flatnonzero((self.f != 0) | (self.g != 0))
        size, iv = n + 2 + len(products), n + 1
        rows, rhs = self._q_constraints(size)
        for sign, bound in [(1, U), (-1, L)]:
            r = np.zeros(size)
            r[iv] = sign
            r[n] = -sign * bound
            rows.append(r)
            rhs.append(0.0)
        for j, z in enumerate(products):
            lo, hi = self.lower[z], self.upper[z]
            for aq, at, au, aw in [
                (L, lo, -L * lo, -1),
                (U, hi, -U * hi, -1),
                (-U, -lo, U * lo, 1),
                (-L, -hi, L * hi, 1),
            ]:
                r = np.zeros(size)
                r[z] = aq
                r[iv] = at
                r[n] = au
                r[n + 2 + j] = aw
                rows.append(r)
                rhs.append(0.0)
        r = np.zeros(size)
        r[:n] = L * self.g - self.b
        r[n] = L * self.Y
        rows.append(r)
        rhs.append(0.0)
        r = np.zeros(size)
        r[:n] = self.b - U * self.g
        r[n] = -U * self.Y
        rows.append(r)
        rhs.append(0.0)
        e1 = np.zeros(size)
        e1[:n] = self.f
        e1[n] = self.Y
        e2 = np.zeros(size)
        e2[:n] = self.b
        e2[iv] = -self.Y
        e2[n + 2 :] = -self.g[products]
        obj = np.zeros(size)
        obj[:n] = self.a
        obj[iv] = -self.Y
        obj[n + 2 :] = -self.f[products]
        result = self._run(obj, rows, rhs, [e1, e2], [1.0, 0.0])
        return None if result is None else (float(result[0].fun), result[1], result[2])

    def solve(self, **options):
        if self.lp(self.b, self.g) is None:
            return dict(
                feasible=False, lower=np.inf, upper=np.inf, q=None, nodes=0, residual=0.0, resolved=True
            )
        return dict(feasible=True, **super().solve(**options))


def solve(ca, cb, y, groups, lower=0.5, upper=1.0, A=None, rhs=None, **options):
    a, f, _ = aggregate(np.asarray(ca), np.asarray(y), groups)
    b, g, _ = aggregate(np.asarray(cb), np.asarray(y), groups)
    return PolyRecognition(a, f, b, g, float(np.sum(y)), lower, upper, A, rhs).solve(**options)


def mean_rows(weights, low, high):
    w = np.asarray(weights, float)
    w = w / w.sum()
    return np.array([w, -w]), np.array([high, -low])
