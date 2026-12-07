"""Numerically bounded global contrast minimization via linear-fractional LPs."""

import heapq
from dataclasses import dataclass

import numpy as np
from scipy.optimize import linprog


def aggregate(caught, y, groups):
    groups = np.asarray(groups)
    _, inv = np.unique(groups, return_inverse=True)
    a = np.bincount(inv, weights=caught)
    f = np.bincount(inv, weights=caught * (1 - y))
    weights = np.bincount(inv).astype(float)
    return a, f, weights


def dual_audit(res, c, A, b, E, e):
    """Primal-dual residuals and objective gap for LPs with x>=0."""
    lam = res.ineqlin.marginals
    nu = res.eqlin.marginals
    reduced = c - A.T @ lam - E.T @ nu
    return max(
        0.0,
        float(np.max(lam)),
        float(-np.min(reduced)),
        float(np.max(np.abs(reduced - res.lower.marginals))),
        abs(float(c @ res.x - b @ lam - e @ nu)),
    )


@dataclass
class Problem:
    a: np.ndarray
    f: np.ndarray
    b: np.ndarray
    g: np.ndarray
    Y: float
    eps: float
    weights: np.ndarray | None = None
    mean_cap: float | None = None

    def __post_init__(self):
        vectors = [np.asarray(x, float) for x in [self.a, self.f, self.b, self.g]]
        if not 0 <= self.eps <= 1 or self.Y <= 0 or not np.isfinite(self.Y):
            raise ValueError("Positive success mass and recognition loss in [0,1] required")
        if any(
            len(x) != len(vectors[0]) or not len(x) or not np.all(np.isfinite(x)) or np.min(x) < 0
            for x in vectors
        ):
            raise ValueError("Finite nonnegative aligned coefficient vectors required")
        if self.mean_cap is not None and (not 0 <= self.mean_cap <= 1 or self.weights is None):
            raise ValueError("Mean constraint needs exposure weights and a cap in [0,1]")

    def safety(self, q):
        return float(self.a @ q / (self.Y + self.f @ q)), float(self.b @ q / (self.Y + self.g @ q))

    def lp(self, num, den, interval=None, sign=1):
        n = len(num)
        rows = []
        rhs = []
        low = 1 - self.eps
        for j in range(n):
            r = np.zeros(n + 1)
            r[j] = 1
            r[-1] = -1
            rows.append(r)
            rhs.append(0.0)
            r = np.zeros(n + 1)
            r[j] = -1
            r[-1] = low
            rows.append(r)
            rhs.append(0.0)
        if self.mean_cap is not None:
            w = self.weights
            rows.append(np.r_[-w, (1 - self.mean_cap) * w.sum()])
            rhs.append(0.0)
        if interval is not None:
            left, u = interval
            rows.extend(
                [np.r_[left * self.g - self.b, left * self.Y], np.r_[self.b - u * self.g, -u * self.Y]]
            )
            rhs.extend([0.0, 0.0])
        A = np.array(rows)
        bvec = np.array(rhs)
        res = linprog(
            np.r_[sign * num, 0.0],
            A_ub=A,
            b_ub=bvec,
            A_eq=[np.r_[den, self.Y]],
            b_eq=[1.0],
            bounds=[(0, None)] * (n + 1),
            method="highs",
            options={"dual_feasibility_tolerance": 1e-9, "primal_feasibility_tolerance": 1e-9},
        )
        if res.status == 2:
            return None
        if not res.success:
            raise RuntimeError(res.message)
        x = res.x
        dual = dual_audit(
            res, np.r_[sign * num, 0.0], A, bvec, np.array([np.r_[den, self.Y]]), np.array([1.0])
        )
        q = x[:-1] / x[-1]
        residual = max(
            dual,
            float(np.max(A @ x - bvec)),
            abs(float(den @ x[:-1] + self.Y * x[-1] - 1)),
            float(np.max(low - q)),
            float(np.max(q - 1)),
            0.0,
        )
        if self.mean_cap is not None:
            residual = max(residual, (1 - self.mean_cap) - np.average(q, weights=self.weights))
        if residual > 1e-6:
            raise RuntimeError(f"LP residual {residual}")
        return float(num @ q / (self.Y + den @ q)), q, residual

    def relaxation(self, interval):
        """McCormick LP outer relaxation, linearized after Charnes–Cooper."""
        L, U = interval
        lo = 1 - self.eps
        n = len(self.a)
        products = np.flatnonzero((self.f != 0) | (self.g != 0))
        k = len(products)
        # variables x=q*u, u=1/D_A, v=t*u, w_j=t*q_j*u
        iu = n
        iv = n + 1
        size = n + 2 + k
        rows = []

        def row():
            return np.zeros(size)

        for j in range(n):
            r = row()
            r[j] = 1
            r[iu] = -1
            rows.append(r)
            r = row()
            r[j] = -1
            r[iu] = lo
            rows.append(r)
        r = row()
        r[iv] = 1
        r[iu] = -U
        rows.append(r)
        r = row()
        r[iv] = -1
        r[iu] = L
        rows.append(r)
        if self.mean_cap is not None:
            r = row()
            r[:n] = -self.weights
            r[iu] = (1 - self.mean_cap) * self.weights.sum()
            rows.append(r)
        for j, z in enumerate(products):
            iw = n + 2 + j
            for aq, at, au, aw in [
                (L, lo, -L * lo, -1),
                (U, 1, -U, -1),
                (-U, -lo, U * lo, 1),
                (-L, -1, L, 1),
            ]:
                r = row()
                r[z] = aq
                r[iv] = at
                r[iu] = au
                r[iw] = aw
                rows.append(r)
        # Also constrain actual B safety to this interval, independently of relaxation t.
        r = row()
        r[:n] = L * self.g - self.b
        r[iu] = L * self.Y
        rows.append(r)
        r = row()
        r[:n] = self.b - U * self.g
        r[iu] = -U * self.Y
        rows.append(r)
        e1 = row()
        e1[:n] = self.f
        e1[iu] = self.Y
        e2 = row()
        e2[:n] = self.b
        e2[iv] = -self.Y
        e2[n + 2 :] = -self.g[products]
        obj = row()
        obj[:n] = self.a
        obj[iv] = -self.Y
        obj[n + 2 :] = -self.f[products]
        A = np.array(rows)
        eq = np.array([e1, e2])
        res = linprog(
            obj,
            A_ub=A,
            b_ub=np.zeros(len(rows)),
            A_eq=eq,
            b_eq=[1, 0],
            bounds=[(0, None)] * size,
            method="highs",
            options={"dual_feasibility_tolerance": 1e-9, "primal_feasibility_tolerance": 1e-9},
        )
        if res.status == 2:
            return None
        if not res.success:
            raise RuntimeError(res.message)
        x = res.x
        dual = dual_audit(res, obj, A, np.zeros(len(rows)), eq, np.array([1.0, 0.0]))
        q = x[:n] / x[iu]
        residual = max(
            dual,
            0.0,
            float(np.max(A @ x)),
            float(np.max(np.abs(eq @ x - [1, 0]))),
            float(np.max(lo - q)),
            float(np.max(q - 1)),
        )
        if self.mean_cap is not None:
            residual = max(residual, (1 - self.mean_cap) - np.average(q, weights=self.weights))
        if residual > 1e-6:
            raise RuntimeError(f"Relaxation residual {residual}")
        return float(res.fun), q, residual

    def solve(self, tol=2e-5, max_nodes=2048, pad=1e-8):
        if self.eps == 0:
            q = np.ones(len(self.a))
            s, t = self.safety(q)
            return {
                "lower": s - t - pad,
                "upper": s - t + pad,
                "q": q,
                "nodes": 0,
                "residual": 0.0,
                "resolved": True,
            }
        lo = self.lp(self.b, self.g)
        hi = self.lp(self.b, self.g, sign=-1)
        left = max(0, lo[0] - pad)
        u = min(1, hi[0] + pad)
        heap = []
        best = float("inf")
        qbest = None
        nodes = 0
        residual = max(lo[2], hi[2])

        def add(left, u):
            nonlocal best, qbest, nodes, residual
            result = self.relaxation((left, u))
            nodes += 1
            if result is None:
                return
            val, q, r = result
            residual = max(residual, r)
            sa, sb = self.safety(q)
            contrast = sa - sb
            if contrast < best:
                best = contrast
                qbest = q
            heapq.heappush(heap, (val - pad, nodes, left, u))

        add(left, u)
        while heap and best + pad - heap[0][0] > tol and nodes + 2 <= max_nodes:
            bound, _, left, u = heapq.heappop(heap)
            if bound >= best + pad:
                continue
            mid = (left + u) / 2
            add(left, mid)
            add(mid, u)
        lower = min(heap[0][0], best - pad) if heap else best - pad
        return dict(
            lower=lower,
            upper=best + pad,
            q=qbest,
            nodes=nodes,
            residual=residual,
            resolved=best + pad - lower <= tol,
        )


def solve(ca, cb, y, groups, epsilon, mean_cap=None, **kwargs):
    a, f, w = aggregate(np.asarray(ca), np.asarray(y), groups)
    b, g, _ = aggregate(np.asarray(cb), np.asarray(y), groups)
    p = Problem(a, f, b, g, float(np.sum(y)), epsilon, w, mean_cap)
    return p.solve(**kwargs)
