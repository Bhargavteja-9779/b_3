"""Kernel-ridge models operating on a precomputed kernel. Variance components by in-fold Haseman-Elston regression so that no
information from validation lines enters hyper-parameter choice. GBLUP == ridge-regression BLUP (Henderson 1975 equivalence)."""
import numpy as np
from scipy.linalg import cho_factor, cho_solve

def he_heritability(K, y, lo=0.05, hi=0.95):
    """HE regression of y_i y_j on K_ij (i != j) with y standardised: slope = sigma_g^2 (kernel scaled to mean diagonal 1)."""
    ys = (y - y.mean()) / (y.std() + 1e-12)
    K = K / np.mean(np.diag(K))
    num = ys @ K @ ys - np.sum(np.diag(K) * ys ** 2)
    den = np.sum(K ** 2) - np.sum(np.diag(K) ** 2)
    return float(np.clip(num / den, lo, hi))

class KernelRidge:
    """f(x) = mu + k(x, X) (K + lambda I)^-1 (y - mu); lambda = (1-h2)/h2 from HE (kernel normalised to mean diag 1)."""
    name = "kernel"
    def fit(self, K_tt, y, h2=None):
        self.mu = float(y.mean()); self.scale = float(np.mean(np.diag(K_tt)))
        self.h2 = he_heritability(K_tt, y) if h2 is None else float(h2)
        self.lam = (1 - self.h2) / self.h2
        A = K_tt / self.scale + self.lam * np.eye(len(y))
        self.c = cho_factor(A, lower=True, check_finite=False)
        self.alpha = cho_solve(self.c, y - self.mu, check_finite=False)
        return self
    def predict(self, K_vt):
        return self.mu + (K_vt / self.scale) @ self.alpha
    def solve(self, B):
        return cho_solve(self.c, B, check_finite=False)

def gaussian_kernel_from_distance(D, theta):
    return np.exp(-(D ** 2) / theta)


def reml_h2(K, y, lo=0.02, hi=0.98, n_grid=60):
    """EMMA-style REML for y = mu + g + e, g ~ N(0, s_g K), e ~ N(0, s_e I); returns h2 = s_g/(s_g+s_e) (grid + refinement on delta=s_e/s_g)."""
    K = K / np.mean(np.diag(K)); n = len(y)
    H = np.eye(n) - 1.0 / n                      # remove the intercept (REML with fixed mean)
    w, U = np.linalg.eigh(H @ K @ H)
    idx = np.argsort(w)[::-1][: n - 1]; w = np.maximum(w[idx], 0); U = U[:, idx]
    z2 = (U.T @ (y - y.mean())) ** 2; m = n - 1
    def nll(delta):
        d = w + delta
        s2 = np.sum(z2 / d) / m
        return 0.5 * (m * np.log(s2) + np.sum(np.log(d)))
    grid = np.exp(np.linspace(np.log(1e-3), np.log(1e3), n_grid))
    v = np.array([nll(d) for d in grid]); i = int(np.argmin(v))
    a, b = grid[max(i - 1, 0)], grid[min(i + 1, n_grid - 1)]
    for _ in range(40):                          # golden-section refinement
        c1, c2 = b - 0.618 * (b - a), a + 0.618 * (b - a)
        if nll(c1) < nll(c2): b = c2
        else: a = c1
    delta = 0.5 * (a + b)
    return float(np.clip(1.0 / (1.0 + delta), lo, hi))
