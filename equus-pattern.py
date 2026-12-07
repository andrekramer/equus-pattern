import numpy as np


class EquusPattern:
    """
    Closed-loop Equus Pattern learner (N -> 2^N -> 2N -> N) over native
    complex dual states (C^N ≅ R^{2N}, dtype=np.complex128).

    Key Mechanics:
      1. Pure Complex Rotation (z * e^{i*omega}): Real boundary corrections
         naturally rotate into the conjugate imaginary axis without phase distortion,
         allowing omega to lock onto true harmonic frequencies.
      2. Coherent Drift vs. High-Frequency Jitter Separation:
         - r_jitter tracks (e_t - fast_err)^2 -> spikes instantly on zero-mean noise,
           collapsing Squeeze gain K_t so the orbiting state ignores noise bursts.
         - fast_err tracks persistent directional bias -> spikes Vigilance on regime shifts.
    """

    def __init__(
        self,
        n_dims: int,
        lift_dims: int | None = None,
        vigilance_rho: float = 1.4,
        lr_omega: float = 0.055,
        lr_w: float = 0.025,
        damping: float = 0.005,
        r_max: float = 5.0,
        seed: int = 42,
    ):
        self.n_dims = n_dims
        self.lift_dims = lift_dims if lift_dims is not None else max(8, min(2**n_dims * 4, 128))
        self.rho = vigilance_rho
        self.lr_omega = lr_omega
        self.lr_w = lr_w
        self.damping = damping
        self.r_max = r_max
        self.eps = 1e-6

        rng = np.random.default_rng(seed)

        # 2N dual state stored as N complex numbers: z = a + ib ("Rider" + "Horse")
        self.z = np.zeros(n_dims, dtype=np.complex128)
        # Intrinsic angular frequencies
        self.omega = rng.uniform(0.15, 0.35, size=n_dims)

        # Dual uncertainty trackers (2N)
        self.p_state = np.full(n_dims, 0.15, dtype=np.float64)   # Model uncertainty
        self.r_jitter = np.full(n_dims, 0.01, dtype=np.float64)  # High-freq sensor noise
        self.fast_err = np.zeros(n_dims, dtype=np.float64)       # Coherent directional drift

        # Orthonormal complex lifting & readout bases
        raw_basis = rng.standard_normal((self.lift_dims, n_dims)) + 1j * rng.standard_normal(
            (self.lift_dims, n_dims)
        )
        q_basis, _ = np.linalg.qr(raw_basis)
        self.W_lift = q_basis.astype(np.complex128)
        self.W_proj = q_basis.conj().T.copy()

    def _orbit_prior(self) -> np.ndarray:
        """Advance complex dual state one step along its phase orbit."""
        return (1.0 - self.damping) * (self.z * np.exp(1j * self.omega))

    def predict(self) -> np.ndarray:
        """Project next-step orbiting dual state onto the real N boundary."""
        return np.real(self._orbit_prior())

    def step(self, x_t: np.ndarray) -> dict:
        """Execute one closed-loop Sense -> Lift -> Retain -> Squeeze cycle."""
        x_t = np.asarray(x_t, dtype=np.float64)

        # ------------------------------------------------------------------
        # 1. SENSE (N): Orbit-first prediction & jitter vs. drift separation
        # ------------------------------------------------------------------
        z_prior = self._orbit_prior()
        x_hat = np.real(z_prior)
        e_t = x_t - x_hat

        # Separate coherent regime drift from step-to-step zero-mean jitter
        prev_fast = self.fast_err.copy()
        self.fast_err = 0.55 * self.fast_err + 0.45 * e_t
        jitter_sq = (e_t - prev_fast) ** 2

        # Fast-recovering sensor noise variance (drops quickly once burst ends)
        self.r_jitter = 0.70 * self.r_jitter + 0.30 * jitter_sq

        # Normalized coherent surprise (high on regime shift, low on zero-mean noise)
        surprise = np.linalg.norm(
            self.fast_err / np.sqrt(self.r_jitter + 0.02)
        ) / np.sqrt(self.n_dims)
        vigilance = 1.0 / (1.0 + np.exp(-5.0 * (surprise - self.rho)))

        # ------------------------------------------------------------------
        # 2. SQUEEZE GAIN (2N): Bounded Kalman-ART precision ratio
        # ------------------------------------------------------------------
        # Plasticity p_state expands only when coherent vigilance opens
        self.p_state = (
            0.88 * self.p_state
            + 0.001
            + 0.45 * vigilance * (self.fast_err**2)
        )
        k_gain = self.p_state / (self.p_state + self.r_jitter + self.eps)
        u_t = k_gain * e_t

        # ------------------------------------------------------------------
        # 3. LIFT (N -> 2^N): Phase-preserving complex harmonic expansion
        # ------------------------------------------------------------------
        h_linear = self.W_lift @ u_t
        h_lifted = h_linear / np.sqrt(1.0 + np.abs(h_linear) ** 2)

        # ------------------------------------------------------------------
        # 4. RETAIN & RADIAL SQUEEZE (2^N -> 2N -> N)
        # ------------------------------------------------------------------
        # Pure real-axis boundary correction; e^{i*omega} rotates it into Im(z)
        delta_z = np.real(self.W_proj @ h_lifted)
        z_raw = z_prior + delta_z

        # Exact phase-gradient update: dRe(z * e^{iw})/dw = -Im(z * e^{iw})
        amp_sq = np.abs(z_prior) ** 2 + 0.25
        grad_omega = u_t * (-np.imag(z_prior)) / amp_sq
        self.omega += self.lr_omega * (0.35 + 0.65 * vigilance) * grad_omega

        # Online cross-channel coupling update (gated by vigilance)
        self.W_proj = 0.995 * self.W_proj + self.lr_w * vigilance * np.outer(
            u_t.astype(np.complex128), np.conj(h_lifted)
        )
        self.W_proj = 0.92 * self.W_proj + 0.08 * self.W_lift.conj().T

        # Radial lunge-line constraint
        radii = np.abs(z_raw)
        lunge_scale = np.minimum(1.0, self.r_max / (radii + self.eps))
        self.z = z_raw * lunge_scale

        return {
            "prediction": x_hat,
            "error": e_t,
            "surprise": float(surprise),
            "vigilance": float(vigilance),
            "k_gain_mean": float(np.mean(k_gain)),
            "z_state": self.z.copy(),
        }


# ==========================================================================
# Live Streaming Benchmark: Coupled Harmonics, Noise Burst & Regime Shift
# ==========================================================================
if __name__ == "__main__":
    rng = np.random.default_rng(7)
    n_dims = 3
    steps = 300

    learner = EquusPattern(n_dims=n_dims, vigilance_rho=1.35, seed=7)
    ema_baseline = np.zeros(n_dims)

    equus_mse, baseline_mse = [], []
    vigilance_trace, gain_trace = [], []

    for t in range(steps):
        if t < 150:
            w_true = np.array([0.16, 0.28, 0.42])
            clean_signal = np.array([
                1.4 * np.cos(w_true[0] * t),
                1.1 * np.sin(w_true[1] * t) + 0.3 * np.cos(w_true[0] * t),
                1.2 * np.cos(w_true[2] * t - 0.5),
            ])
        else:
            w_true = np.array([0.38, 0.14, 0.55])
            clean_signal = np.array([
                1.3 * np.sin(w_true[0] * t),
                1.2 * np.cos(w_true[1] * t) - 0.4 * np.sin(w_true[0] * t),
                1.0 * np.sin(w_true[2] * t + 0.8),
            ])

        noise_std = 0.55 if (100 <= t < 140) else 0.05
        x_t = clean_signal + rng.normal(0.0, noise_std, size=n_dims)

        out = learner.step(x_t)
        equus_mse.append(np.mean((clean_signal - out["prediction"]) ** 2))
        vigilance_trace.append(out["vigilance"])
        gain_trace.append(out["k_gain_mean"])

        baseline_mse.append(np.mean((clean_signal - ema_baseline) ** 2))
        ema_baseline = 0.7 * ema_baseline + 0.3 * x_t

    print("=== EquusPattern (C^N Complex Closed-Loop Learner) Benchmark ===")
    print(f"1. Steady Tracking (steps 50–99)   | Equus MSE: {np.mean(equus_mse[50:100]):.4f} | Open-Loop EMA MSE: {np.mean(baseline_mse[50:100]):.4f}")
    print(f"2. 10x Noise Burst (steps 100–139) | Equus MSE: {np.mean(equus_mse[100:140]):.4f} | Open-Loop EMA MSE: {np.mean(baseline_mse[100:140]):.4f}")
    print(f"3. Regime Shift Shock (t=150..158) | Mean Vigilance Gate: {np.mean(vigilance_trace[150:159]):.3f} (vs {np.mean(vigilance_trace[70:95]):.3f} steady)")
    print(f"4. Squeeze Gain K_t (Noise vs Shift)| Noise Burst K: {np.mean(gain_trace[110:140]):.3f} | Regime Shift K: {np.mean(gain_trace[150:165]):.3f}")
    print(f"5. Post-Shift Lock-In (steps 220–299)| Equus MSE: {np.mean(equus_mse[220:300]):.4f} | Open-Loop EMA MSE: {np.mean(baseline_mse[220:300]):.4f}")
    print(f"Learned Phase Frequencies (omega)  : {np.round(learner.omega, 3)} (True Regime 2: {w_true})")