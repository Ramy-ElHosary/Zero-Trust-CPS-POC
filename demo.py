import numpy as np

from src.grid import load_grid, build_H
from src.cyber import build_B, build_A
from src.attacker import generate_fdi_targets
from src.zt_policy import binary_zt, safety_aware_zt
from src.results import run_scenario, print_summary, plot_comparison


def no_defense(trust, is_sensor):
    return ["full"] * len(trust)


def main():
    print("Loading IEEE 30-bus power grid...")
    net = load_grid()
    H = build_H(net)
    print(f"  H matrix: {H.shape[0]} measurements x {H.shape[1]} state variables")

    print("Building cyber layer (55-node infection graph)...")
    B = build_B()
    A = build_A(H.shape[0])

    print("Generating FDI attack samples (n=500)...")
    rng = np.random.default_rng(42)
    fdi_targets = generate_fdi_targets(H, n_samples=500, rng=rng)

    print("Running 3 scenarios over 40 time steps each...")
    scenarios = [
        run_scenario("No defense",      no_defense,      H, B, A, fdi_targets),
        run_scenario("Standard ZT",     binary_zt,       H, B, A, fdi_targets),
        run_scenario("Safety-aware ZT", safety_aware_zt, H, B, A, fdi_targets),
    ]

    print_summary(scenarios)
    plot_comparison(scenarios)


if __name__ == "__main__":
    main()
