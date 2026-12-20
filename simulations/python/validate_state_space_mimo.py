#!/usr/bin/env python3
"""
TATTO-04: Universal State-Space MIMO/SISO Validation Engine (Python)
--------------------------------------------------------------------
100% dimension-agnostic verification of:
  - Kalman controllability/observability rank tests
  - Popov-Belevitch-Hautus (PBH) modal rank test (stabilizability/detectability)
  - Finite-horizon Gramians via Van Loan block matrix exponential
  - Infinite-horizon Gramians via continuous Lyapunov equations (Hurwitz gate)
  - ZOH exact discretization (Phi, Gamma) via Van Loan block exponential
  - Similarity transformation invariance (characteristic poly & G(s))
  - Ackermann pole placement (SISO, handles repeated poles) & Kautsky-Nichols-
    Van Dooren pole placement (MIMO via scipy.signal.place_poles)
  - Exact reference prefilter N for general D != 0 (Rosenbrock P(0) & Schur)
    plus quantification of the steady-state bias if -D*K is omitted
  - Luenberger observer with exact direct-feedthrough cancellation
  - Separation principle spectral verification & high-accuracy ODE integration

Generates:
  - simulations/python/results_metrics.json
  - figures/validation_mimo_plants.png
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from numpy.linalg import eig, eigvals, inv, matrix_rank, norm, pinv, svd
from scipy.integrate import solve_ivp
from scipy.linalg import expm, solve_continuous_lyapunov
from scipy.signal import place_poles


# ---------------------------------------------------------------------------
# Helper numerical routines (dimension-agnostic)
# ---------------------------------------------------------------------------

def unique_eigenvalues(eigs: np.ndarray, tol: float = 1e-6) -> List[complex]:
    """Cluster numerically identical eigenvalues to evaluate PBH per mode."""
    clusters: List[complex] = []
    for lam in eigs:
        if not any(abs(lam - c) < tol for c in clusters):
            clusters.append(complex(lam))
    return sorted(clusters, key=lambda z: (round(z.real, 6), round(z.imag, 6)))


def ackermann_siso(A: np.ndarray, b: np.ndarray, poles: List[complex]) -> np.ndarray:
    """Ackermann's formula (1972) for SISO controllable pair (A, b).
    Supports distinct AND repeated desired eigenvalues.
    """
    n = A.shape[0]
    b = b.reshape(n, 1)
    C_mat = np.hstack([np.linalg.matrix_power(A, k) @ b for k in range(n)])
    if matrix_rank(C_mat) < n:
        raise ValueError("Pair (A, b) is not controllable; Ackermann infeasible.")
    coeffs = np.poly(poles)  # monic polynomial: s^n + c_1 s^(n-1) + ... + c_n
    phi_A = np.zeros((n, n), dtype=complex)
    for idx, c in enumerate(coeffs):
        power = n - idx
        phi_A += c * np.linalg.matrix_power(A, power)
    phi_A = np.real_if_close(phi_A, tol=1e5).astype(float)
    e_n = np.zeros((1, n))
    e_n[0, n - 1] = 1.0
    K = e_n @ inv(C_mat) @ phi_A
    return K.astype(float)


def van_loan_controllability_gramian(A: np.ndarray, B: np.ndarray, T: float) -> np.ndarray:
    """Exact finite-horizon controllability Gramian W_c(T) via Van Loan expm."""
    n = A.shape[0]
    BBt = B @ B.T
    M = np.block([
        [-A, BBt],
        [np.zeros((n, n)), A.T],
    ]) * T
    E = expm(M)
    F12 = E[:n, n:]
    F22 = E[n:, n:]
    Wc = F22.T @ F12
    return 0.5 * (Wc + Wc.T)


def van_loan_observability_gramian(A: np.ndarray, C: np.ndarray, T: float) -> np.ndarray:
    """Exact finite-horizon observability Gramian W_o(T) via duality."""
    return van_loan_controllability_gramian(A.T, C.T, T)


def zoh_discretize(A: np.ndarray, B: np.ndarray, Ts: float) -> Tuple[np.ndarray, np.ndarray]:
    """Exact zero-order hold discretization (Phi, Gamma) via Van Loan expm."""
    n, m = B.shape
    M = np.block([
        [A, B],
        [np.zeros((m, n)), np.zeros((m, m))],
    ]) * Ts
    E = expm(M)
    return E[:n, :n], E[:n, n:]


def spectral_hausdorff(eigs_a: np.ndarray, eigs_b: np.ndarray) -> float:
    """Maximum bidirectional nearest-neighbor distance between two spectra."""
    d_ab = max(float(np.min(np.abs(eigs_a - lam))) for lam in eigs_b)
    d_ba = max(float(np.min(np.abs(eigs_b - lam))) for lam in eigs_a)
    return max(d_ab, d_ba)


def serialize_complex_list(vals: np.ndarray) -> List[Dict[str, float]]:
    out = []
    for z in sorted(vals, key=lambda v: (round(float(np.real(v)), 7), round(float(np.imag(v)), 7))):
        im = float(np.imag(z))
        if abs(im) < 1e-12:
            im = 0.0
        out.append({"re": round(float(np.real(z)), 10), "im": round(im, 10)})
    return out


# ---------------------------------------------------------------------------
# Generic Agnostic Engine
# ---------------------------------------------------------------------------

class StateSpaceControllerObserver:
    """Generic continuous-time LTI state-space plant + state-feedback + Luenberger observer."""

    def __init__(
        self,
        A: np.ndarray,
        B: np.ndarray,
        C: np.ndarray,
        D: np.ndarray,
        K: Optional[np.ndarray] = None,
        L: Optional[np.ndarray] = None,
        N: Optional[np.ndarray] = None,
    ) -> None:
        self.A = np.array(A, dtype=float)
        self.B = np.array(B, dtype=float)
        self.C = np.array(C, dtype=float)
        self.D = np.array(D, dtype=float)

        n, n2 = self.A.shape
        if n != n2:
            raise ValueError(f"A must be square, got {self.A.shape}")
        if self.B.shape[0] != n:
            raise ValueError(f"B rows ({self.B.shape[0]}) != n ({n})")
        if self.C.shape[1] != n:
            raise ValueError(f"C cols ({self.C.shape[1]}) != n ({n})")
        m = self.B.shape[1]
        p = self.C.shape[0]
        if self.D.shape != (p, m):
            raise ValueError(f"D must be {(p, m)}, got {self.D.shape}")

        self.n, self.m, self.p = n, m, p
        self.K = None if K is None else np.array(K, dtype=float).reshape(m, n)
        self.L = None if L is None else np.array(L, dtype=float).reshape(n, p)
        self.N = None if N is None else np.array(N, dtype=float).reshape(m, p)

    # --- Structural properties ---
    def controllability_matrix(self) -> np.ndarray:
        return np.hstack([np.linalg.matrix_power(self.A, k) @ self.B for k in range(self.n)])

    def observability_matrix(self) -> np.ndarray:
        return np.vstack([self.C @ np.linalg.matrix_power(self.A, k) for k in range(self.n)])

    def structural_analysis(self, T_gram: float = 1.5, Ts: float = 0.05) -> Dict:
        eigs_ol = eigvals(self.A)
        is_hurwitz = bool(np.all(np.real(eigs_ol) < -1e-12))

        C_mat = self.controllability_matrix()
        O_mat = self.observability_matrix()
        rank_C = int(matrix_rank(C_mat))
        rank_O = int(matrix_rank(O_mat))

        # PBH modal test
        pbh_modes = []
        is_stabilizable = True
        is_detectable = True
        for lam in unique_eigenvalues(eigs_ol):
            M_c = np.hstack([lam * np.eye(self.n) - self.A, self.B])
            M_o = np.vstack([lam * np.eye(self.n) - self.A, self.C])
            r_c = int(matrix_rank(M_c, tol=1e-9))
            r_o = int(matrix_rank(M_o, tol=1e-9))
            if lam.real >= -1e-12:
                if r_c < self.n:
                    is_stabilizable = False
                if r_o < self.n:
                    is_detectable = False
            pbh_modes.append({
                "eig_re": round(float(lam.real), 8),
                "eig_im": round(float(lam.imag), 8),
                "rank_pbh_c": r_c,
                "rank_pbh_o": r_o,
                "mode_controllable": r_c == self.n,
                "mode_observable": r_o == self.n,
            })

        # Finite-horizon Gramians (always exist)
        Wc_fin = van_loan_controllability_gramian(self.A, self.B, T_gram)
        Wo_fin = van_loan_observability_gramian(self.A, self.C, T_gram)
        wc_fin_eigs = np.sort(np.real(eigvals(Wc_fin)))
        wo_fin_eigs = np.sort(np.real(eigvals(Wo_fin)))

        # Infinite-horizon Gramians (exist iff A is strictly Hurwitz)
        if is_hurwitz:
            Wc_inf = solve_continuous_lyapunov(self.A, -(self.B @ self.B.T))
            Wo_inf = solve_continuous_lyapunov(self.A.T, -(self.C.T @ self.C))
            res_c = float(norm(self.A @ Wc_inf + Wc_inf @ self.A.T + self.B @ self.B.T, "fro"))
            res_o = float(norm(self.A.T @ Wo_inf + Wo_inf @ self.A + self.C.T @ self.C, "fro"))
            gram_inf = {
                "exists": True,
                "wc_min_eig": float(np.min(np.real(eigvals(Wc_inf)))),
                "wo_min_eig": float(np.min(np.real(eigvals(Wo_inf)))),
                "lyap_res_c": res_c,
                "lyap_res_o": res_o,
            }
        else:
            gram_inf = {
                "exists": False,
                "reason": "Matrix A is not strictly Hurwitz (contains eigenvalue with Re(lambda) >= -1e-12).",
            }

        # Similarity invariance check (deterministic orthogonal-perturbation T)
        rng = np.random.default_rng(42 + self.n * 10 + self.m)
        T_sim = np.eye(self.n) + 0.25 * rng.standard_normal((self.n, self.n))
        while abs(np.linalg.det(T_sim)) < 0.2:
            T_sim = np.eye(self.n) + 0.25 * rng.standard_normal((self.n, self.n))
        T_inv = inv(T_sim)
        At = T_sim @ self.A @ T_inv
        Bt = T_sim @ self.B
        Ct = self.C @ T_inv
        s0 = 1.7 + 2.3j
        G_orig = self.C @ inv(s0 * np.eye(self.n) - self.A) @ self.B + self.D
        G_sim = Ct @ inv(s0 * np.eye(self.n) - At) @ Bt + self.D
        spec_diff = spectral_hausdorff(eigs_ol, eigvals(At))
        G_diff = float(norm(G_orig - G_sim, "fro"))

        # Exact ZOH discretization
        Phi, Gamma = zoh_discretize(self.A, self.B, Ts)

        return {
            "dims": {"n": self.n, "m": self.m, "p": self.p},
            "open_loop_eigs": serialize_complex_list(eigs_ol),
            "is_hurwitz": is_hurwitz,
            "kalman_rank_C": rank_C,
            "kalman_rank_O": rank_O,
            "controllable": rank_C == self.n,
            "observable": rank_O == self.n,
            "stabilizable": is_stabilizable,
            "detectable": is_detectable,
            "pbh_modes": pbh_modes,
            "gramian_finite": {
                "horizon_T": T_gram,
                "wc_rank": int(matrix_rank(Wc_fin, tol=1e-10)),
                "wo_rank": int(matrix_rank(Wo_fin, tol=1e-10)),
                "wc_eigs": [float(v) for v in wc_fin_eigs],
                "wo_eigs": [float(v) for v in wo_fin_eigs],
                "wc_pd": bool(wc_fin_eigs[0] > 1e-10),
                "wo_pd": bool(wo_fin_eigs[0] > 1e-10),
            },
            "gramian_infinite": gram_inf,
            "similarity_invariance": {
                "spectrum_hausdorff_err": spec_diff,
                "transfer_matrix_frob_err_at_s0": G_diff,
            },
            "zoh_discretization": {
                "Ts": Ts,
                "Phi_fro_norm": float(norm(Phi, "fro")),
                "Gamma_fro_norm": float(norm(Gamma, "fro")),
            },
        }

    # --- Prefilter exact (D != 0) vs naive ---
    def compute_exact_prefilter(self) -> Tuple[np.ndarray, float, float]:
        if self.K is None:
            raise ValueError("Gain K must be assigned before computing N.")
        if self.m != self.p:
            raise ValueError("Exact square tracking prefilter requires m == p.")
        A_cl = self.A - self.B @ self.K
        # Method 1: Rosenbrock system matrix P(0)
        P0 = np.block([[self.A, self.B], [self.C, self.D]])
        det_P0 = float(np.linalg.det(P0))
        if abs(det_P0) < 1e-12:
            raise ValueError("Transmission zero at s=0; P(0) singular.")
        rhs = np.vstack([np.zeros((self.n, self.p)), np.eye(self.p)])
        sol = np.linalg.solve(P0, rhs)
        Nx, Nu = sol[:self.n, :], sol[self.n:, :]
        N_rosenbrock = Nu + self.K @ Nx
        # Method 2: Closed-loop Schur complement H0 = D - (C - D*K)*(A - B*K)^(-1)*B
        H0 = self.D - (self.C - self.D @ self.K) @ inv(A_cl) @ self.B
        N_schur = inv(H0)
        method_diff = float(norm(N_rosenbrock - N_schur, "fro"))
        return N_rosenbrock, det_P0, method_diff

    def compute_naive_prefilter_ss_error(self, r_vec: np.ndarray) -> Optional[float]:
        """Compute |y_ss - r|_inf if the erroneous formula -[C(A-BK)^(-1)B - D]^(-1) is used."""
        if self.m != self.p or np.allclose(self.D, 0.0) or self.K is None:
            return None
        A_cl = self.A - self.B @ self.K
        H_naive = -(self.C @ inv(A_cl) @ self.B - self.D)
        if abs(np.linalg.det(H_naive)) < 1e-12:
            return None
        N_naive = inv(H_naive)
        H_exact = self.D - (self.C - self.D @ self.K) @ inv(A_cl) @ self.B
        y_ss_naive = H_exact @ N_naive @ r_vec
        return float(norm(y_ss_naive - r_vec, np.inf))

    # --- Augmented closed-loop matrices & simulation ---
    def simulate(
        self,
        r_vec: np.ndarray,
        x0: np.ndarray,
        xhat0: np.ndarray,
        t_grid: np.ndarray,
    ) -> Dict:
        assert self.K is not None and self.L is not None and self.N is not None
        r_vec = np.asarray(r_vec, dtype=float).reshape(self.p)
        x0 = np.asarray(x0, dtype=float).reshape(self.n)
        xhat0 = np.asarray(xhat0, dtype=float).reshape(self.n)

        A, B, C, D = self.A, self.B, self.C, self.D
        K, L, N = self.K, self.L, self.N

        A_cl = A - B @ K
        A_obs = A - L @ C

        # Augmented in (x, x_tilde) coordinates
        A_aug = np.block([
            [A_cl, B @ K],
            [np.zeros((self.n, self.n)), A_obs],
        ])
        # Augmented in (x, x_hat) coordinates
        A_xh = np.block([
            [A, -B @ K],
            [L @ C, A - B @ K - L @ C],
        ])
        T_sep = np.block([
            [np.eye(self.n), np.zeros((self.n, self.n))],
            [np.eye(self.n), -np.eye(self.n)],
        ])
        sep_transform_err = float(norm(T_sep @ A_xh @ T_sep - A_aug, "fro"))

        eigs_cl = eigvals(A_cl)
        eigs_obs = eigvals(A_obs)
        eigs_aug = eigvals(A_aug)
        eigs_union = np.concatenate([eigs_cl, eigs_obs])
        sep_spec_err = spectral_hausdorff(eigs_aug, eigs_union)

        # Full ODE in (x, x_hat) directly matching the block diagram
        def rhs(t: float, z: np.ndarray) -> np.ndarray:
            x = z[:self.n]
            xhat = z[self.n:]
            u = N @ r_vec - K @ xhat
            y = C @ x + D @ u
            yhat = C @ xhat + D @ u
            ey = y - yhat
            xdot = A @ x + B @ u
            xhatdot = A @ xhat + B @ u + L @ ey
            return np.concatenate([xdot, xhatdot])

        z0 = np.concatenate([x0, xhat0])
        sol = solve_ivp(
            rhs,
            (float(t_grid[0]), float(t_grid[-1])),
            z0,
            method="DOP853",
            t_eval=t_grid,
            rtol=1e-10,
            atol=1e-12,
        )
        if not sol.success:
            raise RuntimeError(f"ODE integration failed: {sol.message}")

        X = sol.y[:self.n, :]          # (n, nt)
        Xhat = sol.y[self.n:, :]       # (n, nt)
        Xtilde = X - Xhat              # (n, nt)
        U = (N @ r_vec)[:, None] - K @ Xhat
        Y = C @ X + D @ U
        Yhat = C @ Xhat + D @ U
        Ey = Y - Yhat
        Ey_check = C @ Xtilde

        feedthrough_cancel_err = float(np.max(np.abs(Ey - Ey_check)))
        err_norm = np.linalg.norm(Xtilde, axis=0)
        ss_err_inf = float(norm(Y[:, -1] - r_vec, np.inf))
        err_final = float(err_norm[-1])
        err_initial = float(err_norm[0])

        # Exact matrix-exponential check at final time (independent of ODE)
        B_xh = np.vstack([B @ N, B @ N])
        z_exact_T = expm(A_xh * t_grid[-1]) @ z0 + np.linalg.solve(
            A_xh, (expm(A_xh * t_grid[-1]) - np.eye(2 * self.n)) @ (B_xh @ r_vec)
        )
        ode_vs_expm_err = float(norm(sol.y[:, -1] - z_exact_T, np.inf))

        # Steady-state overshoot (max component excess relative to step direction)
        max_abs_y = np.max(np.abs(Y), axis=1)

        return {
            "eigs_cl": serialize_complex_list(eigs_cl),
            "eigs_obs": serialize_complex_list(eigs_obs),
            "eigs_aug": serialize_complex_list(eigs_aug),
            "separation_spectrum_err": sep_spec_err,
            "separation_transform_err": sep_transform_err,
            "feedthrough_cancel_err": feedthrough_cancel_err,
            "ode_vs_expm_err": ode_vs_expm_err,
            "err_norm_initial": err_initial,
            "err_norm_final": err_final,
            "err_decay_ratio": float(err_final / max(err_initial, 1e-15)),
            "ss_tracking_err_inf": ss_err_inf,
            "max_abs_y": [float(v) for v in max_abs_y],
            "y_final": [float(v) for v in Y[:, -1]],
            "trajectories": {
                "t": [round(float(v), 6) for v in t_grid],
                "y": [[float(v) for v in row] for row in Y],
                "xtilde_norm": [float(v) for v in err_norm],
            },
        }


# ---------------------------------------------------------------------------
# Plant Suite Definition (4 Distinct Dimensions & Structural Cases)
# ---------------------------------------------------------------------------

def build_and_run_suite() -> Dict:
    t_grid = np.linspace(0.0, 8.0, 161)  # dt = 0.05 s (161 exact sync points)
    results: Dict = {
        "metadata": {
            "project": "TATTO-04",
            "engine": "Python NumPy/SciPy (StateSpaceControllerObserver)",
            "numpy_version": np.__version__,
            "scipy_version": __import__("scipy").__version__,
            "ode_method": "DOP853 (rtol=1e-10, atol=1e-12)",
            "t_span": [float(t_grid[0]), float(t_grid[-1])],
            "n_points": int(len(t_grid)),
        },
        "plants": {},
    }

    # --- Plant 1: n=2, m=1, p=1, D=0 (Damped oscillator / 2nd-order servo) ---
    A1 = np.array([[0.0, 1.0], [-2.0, -0.6]])
    B1 = np.array([[0.0], [1.0]])
    C1 = np.array([[1.0, 0.0]])
    D1 = np.array([[0.0]])
    p1_ctrl = [-2.0 + 2.0j, -2.0 - 2.0j]
    p1_obs = [-8.0, -10.0]
    K1 = ackermann_siso(A1, B1, p1_ctrl)
    L1 = ackermann_siso(A1.T, C1.T, p1_obs).T
    sys1 = StateSpaceControllerObserver(A1, B1, C1, D1, K=K1, L=L1)
    N1, detP1, n_diff1 = sys1.compute_exact_prefilter()
    sys1.N = N1
    r1 = np.array([1.0])
    x0_1 = np.array([0.5, -0.2])
    xh0_1 = np.array([0.0, 0.0])
    sa1 = sys1.structural_analysis(T_gram=1.5, Ts=0.05)
    sim1 = sys1.simulate(r1, x0_1, xh0_1, t_grid)
    results["plants"]["plant_1_siso_d0"] = {
        "label": "Planta 1: Servo/Oscilador SISO (n=2, m=1, p=1, D=0)",
        "status": "PASS",
        "matrices": {"A": A1.tolist(), "B": B1.tolist(), "C": C1.tolist(), "D": D1.tolist()},
        "gains": {"K": K1.tolist(), "L": L1.tolist(), "N": N1.tolist()},
        "desired_poles_ctrl": serialize_complex_list(np.array(p1_ctrl)),
        "desired_poles_obs": serialize_complex_list(np.array(p1_obs)),
        "prefilter_det_P0": detP1,
        "prefilter_method_diff": n_diff1,
        "naive_prefilter_ss_err": None,
        "ic": {"r": r1.tolist(), "x0": x0_1.tolist(), "xhat0": xh0_1.tolist()},
        "structural": sa1,
        "simulation": sim1,
    }

    # --- Plant 2: n=3, m=1, p=1, D=0.5 (Repeated real poles + direct feedthrough) ---
    A2 = np.array([
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0],
        [-1.0, -2.5, -2.0],
    ])
    B2 = np.array([[0.0], [0.0], [1.0]])
    C2 = np.array([[1.0, 0.5, 0.0]])
    D2 = np.array([[0.5]])
    p2_ctrl = [-2.0, -2.0, -3.0]  # repeated real poles -> Ackermann!
    p2_obs = [-8.0, -9.0, -10.0]
    K2 = ackermann_siso(A2, B2, p2_ctrl)
    L2 = ackermann_siso(A2.T, C2.T, p2_obs).T
    sys2 = StateSpaceControllerObserver(A2, B2, C2, D2, K=K2, L=L2)
    N2, detP2, n_diff2 = sys2.compute_exact_prefilter()
    sys2.N = N2
    r2 = np.array([1.0])
    x0_2 = np.array([0.4, -0.3, 0.2])
    xh0_2 = np.array([0.0, 0.0, 0.0])
    naive_err2 = sys2.compute_naive_prefilter_ss_error(r2)
    # Also simulate naive N trajectory for visualization comparison
    H_naive2 = -(C2 @ inv(A2 - B2 @ K2) @ B2 - D2)
    N2_naive = inv(H_naive2)
    sys2_naive = StateSpaceControllerObserver(A2, B2, C2, D2, K=K2, L=L2, N=N2_naive)
    sim2_naive = sys2_naive.simulate(r2, x0_2, xh0_2, t_grid)

    sa2 = sys2.structural_analysis(T_gram=1.5, Ts=0.05)
    sim2 = sys2.simulate(r2, x0_2, xh0_2, t_grid)
    sim2["naive_y"] = sim2_naive["trajectories"]["y"][0]
    sim2["naive_N"] = float(N2_naive[0, 0])
    results["plants"]["plant_2_siso_d_nonzero"] = {
        "label": "Planta 2: Red 3er Orden SISO con D=0.5 (n=3, m=1, p=1, polos repetidos)",
        "status": "PASS",
        "matrices": {"A": A2.tolist(), "B": B2.tolist(), "C": C2.tolist(), "D": D2.tolist()},
        "gains": {"K": K2.tolist(), "L": L2.tolist(), "N": N2.tolist()},
        "desired_poles_ctrl": serialize_complex_list(np.array(p2_ctrl)),
        "desired_poles_obs": serialize_complex_list(np.array(p2_obs)),
        "prefilter_det_P0": detP2,
        "prefilter_method_diff": n_diff2,
        "naive_prefilter_ss_err": naive_err2,
        "ic": {"r": r2.tolist(), "x0": x0_2.tolist(), "xhat0": xh0_2.tolist()},
        "structural": sa2,
        "simulation": sim2,
    }

    # --- Plant 3: n=4, m=2, p=2, D != 0 (Coupled 2-mass MIMO system) ---
    m1, m2 = 1.0, 1.5
    k1, k2, k3 = 2.0, 1.0, 1.5
    c1, c2, c3 = 0.4, 0.3, 0.5
    A3 = np.array([
        [0.0, 1.0, 0.0, 0.0],
        [-(k1 + k2) / m1, -(c1 + c2) / m1, k2 / m1, c2 / m1],
        [0.0, 0.0, 0.0, 1.0],
        [k2 / m2, c2 / m2, -(k2 + k3) / m2, -(c2 + c3) / m2],
    ])
    B3 = np.array([
        [0.0, 0.0],
        [1.0 / m1, 0.1 / m1],
        [0.0, 0.0],
        [0.0, 1.0 / m2],
    ])
    C3 = np.array([
        [1.0, 0.0, 0.0, 0.0],
        [0.0, 0.0, 1.0, 0.0],
    ])
    D3 = np.array([
        [0.20, 0.05],
        [0.00, 0.15],
    ])
    p3_ctrl = [-2.0, -2.5, -3.0, -3.5]
    p3_obs = [-7.0, -8.0, -9.0, -10.0]
    K3 = place_poles(A3, B3, p3_ctrl, method="YT").gain_matrix
    L3 = place_poles(A3.T, C3.T, p3_obs, method="YT").gain_matrix.T
    sys3 = StateSpaceControllerObserver(A3, B3, C3, D3, K=K3, L=L3)
    N3, detP3, n_diff3 = sys3.compute_exact_prefilter()
    sys3.N = N3
    r3 = np.array([1.0, -0.5])
    x0_3 = np.array([0.6, -0.2, -0.5, 0.3])
    xh0_3 = np.array([0.0, 0.0, 0.0, 0.0])
    naive_err3 = sys3.compute_naive_prefilter_ss_error(r3)
    sa3 = sys3.structural_analysis(T_gram=1.5, Ts=0.05)
    sim3 = sys3.simulate(r3, x0_3, xh0_3, t_grid)
    results["plants"]["plant_3_mimo_coupled"] = {
        "label": "Planta 3: 2-Masas Acoplado MIMO con D!=0 (n=4, m=2, p=2)",
        "status": "PASS",
        "matrices": {"A": A3.tolist(), "B": B3.tolist(), "C": C3.tolist(), "D": D3.tolist()},
        "gains": {"K": K3.tolist(), "L": L3.tolist(), "N": N3.tolist()},
        "desired_poles_ctrl": serialize_complex_list(np.array(p3_ctrl)),
        "desired_poles_obs": serialize_complex_list(np.array(p3_obs)),
        "prefilter_det_P0": detP3,
        "prefilter_method_diff": n_diff3,
        "naive_prefilter_ss_err": naive_err3,
        "ic": {"r": r3.tolist(), "x0": x0_3.tolist(), "xhat0": xh0_3.tolist()},
        "structural": sa3,
        "simulation": sim3,
    }

    # --- Plant 4: Degenerate uncontrollable unstable system (n=3, m=1, p=1) ---
    A4 = np.array([
        [-1.0, 0.0, 0.0],
        [0.0, -2.0, 0.0],
        [0.0, 0.0, 1.5],
    ])
    B4 = np.array([[1.0], [1.0], [0.0]])
    C4 = np.array([[1.0, 0.5, 1.0]])
    D4 = np.array([[0.0]])
    sys4 = StateSpaceControllerObserver(A4, B4, C4, D4)
    sa4 = sys4.structural_analysis(T_gram=1.5, Ts=0.05)
    rejection_msg = None
    try:
        ackermann_siso(A4, B4, [-2.0, -3.0, -4.0])
    except ValueError as exc:
        rejection_msg = str(exc)
    assert not sa4["controllable"]
    assert not sa4["stabilizable"]
    assert sa4["observable"]
    assert sa4["detectable"]
    assert not sa4["gramian_infinite"]["exists"]
    assert not sa4["gramian_finite"]["wc_pd"]
    assert rejection_msg is not None

    results["plants"]["plant_4_degen_uncontrollable"] = {
        "label": "Planta 4: Caso Degenerado Inestable No Controlable (n=3, m=1, p=1)",
        "status": "REJECTED_AS_EXPECTED",
        "rejection_message": rejection_msg,
        "matrices": {"A": A4.tolist(), "B": B4.tolist(), "C": C4.tolist(), "D": D4.tolist()},
        "structural": sa4,
    }

    # Global assertions
    for key in ["plant_1_siso_d0", "plant_2_siso_d_nonzero", "plant_3_mimo_coupled"]:
        pl = results["plants"][key]
        assert pl["structural"]["controllable"] and pl["structural"]["observable"]
        assert pl["structural"]["gramian_finite"]["wc_pd"]
        assert pl["structural"]["gramian_infinite"]["exists"]
        assert pl["structural"]["similarity_invariance"]["spectrum_hausdorff_err"] < 1e-10
        assert pl["structural"]["similarity_invariance"]["transfer_matrix_frob_err_at_s0"] < 1e-10
        assert pl["prefilter_method_diff"] < 1e-10
        assert pl["simulation"]["separation_spectrum_err"] < 1e-8
        assert pl["simulation"]["separation_transform_err"] < 1e-12
        assert pl["simulation"]["feedthrough_cancel_err"] < 1e-12
        assert pl["simulation"]["ode_vs_expm_err"] < 1e-7
        assert pl["simulation"]["ss_tracking_err_inf"] < 1e-5
        des_ctrl = np.array([z["re"] + 1j * z["im"] for z in pl["desired_poles_ctrl"]])
        des_obs = np.array([z["re"] + 1j * z["im"] for z in pl["desired_poles_obs"]])
        got_ctrl = np.array([z["re"] + 1j * z["im"] for z in pl["simulation"]["eigs_cl"]])
        got_obs = np.array([z["re"] + 1j * z["im"] for z in pl["simulation"]["eigs_obs"]])
        ctrl_pole_err = spectral_hausdorff(got_ctrl, des_ctrl)
        obs_pole_err = spectral_hausdorff(got_obs, des_obs)
        pl["simulation"]["ctrl_pole_placement_err"] = ctrl_pole_err
        pl["simulation"]["obs_pole_placement_err"] = obs_pole_err
        assert ctrl_pole_err < 1e-5, f"{key}: ctrl pole err {ctrl_pole_err}"
        assert obs_pole_err < 1e-5, f"{key}: obs pole err {obs_pole_err}"

    return results


# ---------------------------------------------------------------------------
# Publication Monochrome Plot Generation
# ---------------------------------------------------------------------------

def generate_figure(results: Dict, out_path: Path) -> None:
    plt.rcParams.update({
        "font.family": "serif",
        "font.size": 9,
        "axes.titlesize": 9.5,
        "axes.titleweight": "bold",
        "axes.labelsize": 8.5,
        "legend.fontsize": 7.5,
        "xtick.labelsize": 7.8,
        "ytick.labelsize": 7.8,
        "axes.linewidth": 0.85,
        "grid.linewidth": 0.45,
        "grid.alpha": 0.55,
    })

    fig, axes = plt.subplots(2, 3, figsize=(13.2, 7.6), dpi=300)
    fig.patch.set_facecolor("white")

    p1 = results["plants"]["plant_1_siso_d0"]
    p2 = results["plants"]["plant_2_siso_d_nonzero"]
    p3 = results["plants"]["plant_3_mimo_coupled"]
    p4 = results["plants"]["plant_4_degen_uncontrollable"]

    t1 = np.array(p1["simulation"]["trajectories"]["t"])
    y1 = np.array(p1["simulation"]["trajectories"]["y"][0])
    e1 = np.array(p1["simulation"]["trajectories"]["xtilde_norm"])

    t2 = np.array(p2["simulation"]["trajectories"]["t"])
    y2 = np.array(p2["simulation"]["trajectories"]["y"][0])
    y2_naive = np.array(p2["simulation"]["naive_y"])
    e2 = np.array(p2["simulation"]["trajectories"]["xtilde_norm"])

    t3 = np.array(p3["simulation"]["trajectories"]["t"])
    y3_1 = np.array(p3["simulation"]["trajectories"]["y"][0])
    y3_2 = np.array(p3["simulation"]["trajectories"]["y"][1])
    e3 = np.array(p3["simulation"]["trajectories"]["xtilde_norm"])

    # (a) Plant 1
    ax = axes[0, 0]
    ax.plot(t1, y1, color="black", lw=1.6, label=r"$y(t)$ (exacto)")
    ax.axhline(1.0, color="#666666", ls="--", lw=1.0, label=r"$r = 1.0$")
    ax.set_title("(a) Planta 1: Servo SISO ($n{=}2, D{=}0$)")
    ax.set_xlabel("Tiempo $t$ [s]")
    ax.set_ylabel("Salida $y(t)$")
    ax.set_xlim(0, 6.0)
    ax.grid(True, linestyle=":")
    ax.legend(loc="lower right", frameon=True, edgecolor="#999999")

    # (b) Plant 2: Exact N vs Naive N (D = 0.5)
    ax = axes[0, 1]
    ax.plot(t2, y2, color="black", lw=1.6, label=r"$\mathbf{N}$ exacto ($e_{ss}\approx 0$)")
    ax.plot(t2, y2_naive, color="#555555", ls="-.", lw=1.35, label=r"$\mathbf{N}$ sin $-\mathbf{DK}$ (sesgo)")
    ax.axhline(1.0, color="#888888", ls="--", lw=0.95, label=r"$r = 1.0$")
    ax.set_title("(b) Planta 2: SISO con $D{=}0.5$ ($n{=}3$, polos rep.)")
    ax.set_xlabel("Tiempo $t$ [s]")
    ax.set_ylabel("Salida $y(t)$")
    ax.set_xlim(0, 6.0)
    ax.grid(True, linestyle=":")
    ax.legend(loc="lower right", frameon=True, edgecolor="#999999")

    # (c) Plant 3: MIMO 2x2
    ax = axes[0, 2]
    ax.plot(t3, y3_1, color="black", lw=1.6, label=r"$y_1(t)$ ($r_1{=}1.0$)")
    ax.plot(t3, y3_2, color="#555555", ls="-.", lw=1.5, label=r"$y_2(t)$ ($r_2{=}-0.5$)")
    ax.axhline(1.0, color="#888888", ls=":", lw=0.95)
    ax.axhline(-0.5, color="#888888", ls=":", lw=0.95)
    ax.set_title(r"(c) Planta 3: MIMO $2\times 2$ ($n{=}4, \mathbf{D}\neq\mathbf{0}$)")
    ax.set_xlabel("Tiempo $t$ [s]")
    ax.set_ylabel(r"Salidas $y_1(t),\, y_2(t)$")
    ax.set_xlim(0, 6.0)
    ax.grid(True, linestyle=":")
    ax.legend(loc="center right", frameon=True, edgecolor="#999999")

    # (d) Estimation error convergence (semilog)
    ax = axes[1, 0]
    eps = 1e-16
    ax.semilogy(t1, np.maximum(e1, eps), color="black", lw=1.5, ls="-", label="Planta 1 ($n{=}2$)")
    ax.semilogy(t2, np.maximum(e2, eps), color="#444444", lw=1.5, ls="--", label="Planta 2 ($n{=}3, D{=}0.5$)")
    ax.semilogy(t3, np.maximum(e3, eps), color="#777777", lw=1.5, ls="-.", label=r"Planta 3 ($n{=}4, \mathbf{D}\neq\mathbf{0}$)")
    ax.set_title(r"(d) Convergencia $\|\tilde{\mathbf{x}}(t)\|_2$ (Observador)")
    ax.set_xlabel("Tiempo $t$ [s]")
    ax.set_ylabel(r"Error $\|\mathbf{x}(t)-\hat{\mathbf{x}}(t)\|_2$")
    ax.set_xlim(0, 3.0)
    ax.set_ylim(1e-12, 10.0)
    ax.grid(True, which="both", linestyle=":")
    ax.legend(loc="upper right", frameon=True, edgecolor="#999999")

    # (e) Separation Principle Spectrum in s-plane
    ax = axes[1, 1]
    def to_xy(lst):
        return np.array([z["re"] for z in lst]), np.array([z["im"] for z in lst])

    for idx, (pl, mk, lbl) in enumerate([
        (p1, "o", "P1"), (p2, "s", "P2"), (p3, "^", "P3")
    ]):
        cx, cy = to_xy(pl["simulation"]["eigs_cl"])
        ox, oy = to_xy(pl["simulation"]["eigs_obs"])
        ax_, ay_ = to_xy(pl["simulation"]["eigs_aug"])
        ax.scatter(cx, cy, marker=mk, s=42, facecolors="none", edgecolors="black", lw=1.1,
                   label=r"$\sigma(\mathbf{A}-\mathbf{BK})$" if idx == 0 else None)
        ax.scatter(ox, oy, marker=mk, s=42, facecolors="#999999", edgecolors="black", lw=0.8,
                   label=r"$\sigma(\mathbf{A}-\mathbf{LC})$" if idx == 0 else None)
        ax.scatter(ax_, ay_, marker="x", s=26, color="black", lw=1.0,
                   label=r"$\sigma(\mathbf{A}_{\mathrm{aug}})$" if idx == 0 else None)

    p4x, p4y = to_xy(p4["structural"]["open_loop_eigs"])
    ax.scatter(p4x[-1:], p4y[-1:], marker="D", s=50, facecolors="white", edgecolors="black", lw=1.4,
               label=r"P4 $\lambda=+1.5$ (no ctrl.)")
    ax.axvline(0.0, color="#444444", ls="--", lw=0.9)
    ax.axhline(0.0, color="#aaaaaa", lw=0.6)
    ax.set_title("(e) Principio de Separación (Plano $s$)")
    ax.set_xlabel(r"$\operatorname{Re}(s)$")
    ax.set_ylabel(r"$\operatorname{Im}(s)$")
    ax.set_xlim(-11.2, 2.5)
    ax.set_ylim(-3.0, 3.0)
    ax.grid(True, linestyle=":")
    ax.legend(loc="upper left", frameon=True, edgecolor="#999999", fontsize=6.7)

    # (f) Finite-horizon Controllability Gramian Eigenvalues
    ax = axes[1, 2]
    names = ["Planta 1\n($n{=}2$)", "Planta 2\n($n{=}3$)", "Planta 3\n($n{=}4$)", "Planta 4\n(degen.)"]
    w_min = [max(pl["structural"]["gramian_finite"]["wc_eigs"][0], 1e-16) for pl in (p1, p2, p3, p4)]
    w_max = [pl["structural"]["gramian_finite"]["wc_eigs"][-1] for pl in (p1, p2, p3, p4)]
    xpos = np.arange(len(names))
    bw = 0.34
    ax.bar(xpos - bw / 2, w_min, width=bw, color="#222222", edgecolor="black", label=r"$\lambda_{\min}(\mathbf{W}_c(T))$")
    ax.bar(xpos + bw / 2, w_max, width=bw, color="#cccccc", edgecolor="black", label=r"$\lambda_{\max}(\mathbf{W}_c(T))$")
    ax.set_yscale("log")
    ax.set_ylim(1e-17, 10.0)
    ax.set_xticks(xpos)
    ax.set_xticklabels(names)
    ax.set_title(r"(f) Espectro de $\mathbf{W}_c(T)$ ($T{=}1.5\,\mathrm{s}$)")
    ax.set_ylabel("Autovalor (escala log)")
    ax.grid(True, axis="y", linestyle=":")
    ax.legend(loc="upper right", frameon=True, edgecolor="#999999")
    ax.annotate("Rango 2 < 3\n(no PD, = 0 exacto)", xy=(3 - bw / 2, 1e-16), xytext=(2.48, 1e-11),
                fontsize=6.8, ha="center",
                bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="#555555", lw=0.65),
                arrowprops=dict(arrowstyle="->", color="black", lw=0.85))

    fig.suptitle(
        "Validación Computacional Agnóstica MIMO/SISO — Motor Genérico StateSpaceControllerObserver (Python / SciPy)",
        fontsize=11,
        fontweight="bold",
        y=0.985,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.955])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    project_root = script_dir.parent.parent
    metrics_path = script_dir / "results_metrics.json"
    fig_path = project_root / "figures" / "validation_mimo_plants.png"

    results = build_and_run_suite()
    metrics_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    generate_figure(results, fig_path)

    print("=== TATTO-04 PYTHON VALIDATION: PASS ===")
    for k, pl in results["plants"].items():
        st = pl["structural"]
        print(f"[{k}] status={pl['status']} dims={st['dims']} "
              f"rankC={st['kalman_rank_C']} rankO={st['kalman_rank_O']} "
              f"stab={st['stabilizable']} det={st['detectable']} "
              f"W_inf={st['gramian_infinite']['exists']}")
        if "simulation" in pl:
            sm = pl["simulation"]
            print(f"   sep_err={sm['separation_spectrum_err']:.2e} "
                  f"cancel_err={sm['feedthrough_cancel_err']:.2e} "
                  f"ode_vs_expm={sm['ode_vs_expm_err']:.2e} "
                  f"ss_err={sm['ss_tracking_err_inf']:.2e} "
                  f"xtilde_end={sm['err_norm_final']:.2e} "
                  f"naive_ss_err={pl['naive_prefilter_ss_err']}")
        else:
            print(f"   rejection='{pl['rejection_message']}'")
    print(f"Saved: {metrics_path}")
    print(f"Saved: {fig_path}")


if __name__ == "__main__":
    main()
