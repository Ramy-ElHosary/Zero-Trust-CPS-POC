import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .attacker import step_worm, sample_compromise, bypass_prob, RHO0
from .zt_policy import update_trust, OBS_WEIGHT
from .cyber import N_NODES, N_SENSORS

N_STEPS = 40


def _observability(A, actions):
    obs_per_node = np.array([OBS_WEIGHT[a] for a in actions])
    # each row of A has exactly one nonzero, so this gives the obs weight per measurement
    measurement_obs = A @ obs_per_node
    return float(measurement_obs.mean())


def run_scenario(label, policy_fn, H, B, A, fdi_targets, n_steps=N_STEPS, seed=42):
    rng = np.random.default_rng(seed)
    rho = np.full(N_NODES, RHO0)
    latched = np.zeros(N_NODES, dtype=float)
    is_sensor = [i < N_SENSORS for i in range(N_NODES)]

    pa_list = []
    obs_list = []

    for _ in range(n_steps):
        # worm dynamics are the same across all policies; B does not change here
        rho = step_worm(rho, B)
        latched = sample_compromise(rho, latched, rng)
        trust = update_trust(rho)
        actions = policy_fn(trust, is_sensor)
        pa = bypass_prob(H, A, latched, fdi_targets, actions)
        obs = _observability(A, actions)
        pa_list.append(pa)
        obs_list.append(obs)

    return {"label": label, "pa": np.array(pa_list), "obs": np.array(obs_list)}


def print_summary(scenarios):
    col_w = 22
    print()
    print(f"{'Policy':<{col_w}} {'Avg bypass prob':>16} {'Avg observability':>18}")
    print("-" * (col_w + 36))
    for s in scenarios:
        print(f"{s['label']:<{col_w}} {s['pa'].mean():>16.4f} {s['obs'].mean():>18.4f}")
    print()
    print("Bypass prob (pa): fraction of FDI attacks that evade the detector (lower is safer).")
    print("Observability: fraction of grid measurements still usable by the operator (higher is better).")
    print()


def plot_comparison(scenarios, save="comparison.png"):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

    for s in scenarios:
        ax1.plot(s["pa"], label=s["label"])
    ax1.set_xlabel("Time step")
    ax1.set_ylabel("Bypass probability (pa)")
    ax1.set_title("Attack success over time")
    ax1.legend()
    ax1.set_ylim(-0.05, 1.05)
    ax1.grid(True, alpha=0.3)

    for s in scenarios:
        ax2.plot(s["obs"], label=s["label"])
    ax2.set_xlabel("Time step")
    ax2.set_ylabel("Observability")
    ax2.set_title("Grid visibility over time")
    ax2.legend()
    ax2.set_ylim(-0.05, 1.05)
    ax2.grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(save, dpi=120)
    plt.close(fig)
    print(f"Plot saved to {save}")
