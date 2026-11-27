"""Latin hypercube and a separable CMA-ES (diagonal covariance), pure Python, box [0,1]^n, deterministic per generation."""
from __future__ import annotations

import math
import random


def latin_hypercube(n: int, dim: int, seed: int) -> list[list[float]]:
    rng = random.Random(seed)
    cols = []
    for _ in range(dim):
        perm = list(range(n))
        rng.shuffle(perm)
        cols.append([(perm[i] + rng.random()) / n for i in range(n)])
    return [[cols[d][i] for d in range(dim)] for i in range(n)]


class SepCMAES:
    def __init__(self, mean: list[float], sigma: float = 0.2, popsize: int = 24, seed: int = 1):
        n = len(mean)
        self.n, self.lam, self.seed = n, popsize, seed
        self.mu = popsize // 2
        w = [math.log(self.mu + 0.5) - math.log(i + 1) for i in range(self.mu)]
        s = sum(w)
        self.w = [x / s for x in w]
        self.mueff = 1 / sum(x * x for x in self.w)
        m = self.mueff
        self.cc = (4 + m / n) / (n + 4 + 2 * m / n)
        self.cs = (m + 2) / (n + m + 5)
        fac = (n + 2) / 3
        self.c1 = min(1.0, fac * 2 / ((n + 1.3) ** 2 + m))
        self.cmu = min(1 - self.c1, fac * 2 * (m - 2 + 1 / m) / ((n + 2) ** 2 + m))
        self.damps = 1 + 2 * max(0.0, math.sqrt((m - 1) / (n + 1)) - 1) + self.cs
        self.chin = math.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))
        self.mean, self.sigma = list(mean), sigma
        self.C = [1.0] * n
        self.pc = [0.0] * n
        self.ps = [0.0] * n
        self.gen = 0

    def ask(self) -> list[list[float]]:
        rng = random.Random(self.seed * 100003 + self.gen)
        pop = []
        for _ in range(self.lam):
            x = [min(1.0, max(0.0, self.mean[i] + self.sigma * math.sqrt(self.C[i]) * rng.gauss(0, 1))) for i in range(self.n)]
            pop.append(x)
        return pop

    def tell(self, xs: list[list[float]], fs: list[float]) -> None:
        order = sorted(range(len(xs)), key=lambda i: fs[i])[: self.mu]
        old = self.mean
        self.mean = [sum(self.w[k] * xs[order[k]][i] for k in range(self.mu)) for i in range(self.n)]
        yw = [(self.mean[i] - old[i]) / self.sigma for i in range(self.n)]
        k = math.sqrt(self.cs * (2 - self.cs) * self.mueff)
        self.ps = [(1 - self.cs) * self.ps[i] + k * yw[i] / math.sqrt(self.C[i]) for i in range(self.n)]
        nps = math.sqrt(sum(p * p for p in self.ps))
        hsig = 1.0 if nps / math.sqrt(1 - (1 - self.cs) ** (2 * (self.gen + 1))) / self.chin < 1.4 + 2 / (self.n + 1) else 0.0
        kc = math.sqrt(self.cc * (2 - self.cc) * self.mueff)
        self.pc = [(1 - self.cc) * self.pc[i] + hsig * kc * yw[i] for i in range(self.n)]
        for i in range(self.n):
            rank_mu = sum(self.w[j] * ((xs[order[j]][i] - old[i]) / self.sigma) ** 2 for j in range(self.mu))
            self.C[i] = ((1 - self.c1 - self.cmu) * self.C[i] + self.c1 * (self.pc[i] ** 2 + (1 - hsig) * self.cc * (2 - self.cc) * self.C[i])
                         + self.cmu * rank_mu)
            self.C[i] = max(self.C[i], 1e-8)
        self.sigma *= math.exp(min(1.0, self.cs / self.damps * (nps / self.chin - 1)))
        self.sigma = min(max(self.sigma, 1e-4), 0.5)
        self.gen += 1

    def state(self) -> dict:
        return {"mean": self.mean, "sigma": self.sigma, "C": self.C, "pc": self.pc, "ps": self.ps, "gen": self.gen, "seed": self.seed, "lam": self.lam}

    @classmethod
    def from_state(cls, s: dict) -> "SepCMAES":
        o = cls(s["mean"], s["sigma"], s["lam"], s["seed"])
        o.C, o.pc, o.ps, o.gen = s["C"], s["pc"], s["ps"], s["gen"]
        return o
