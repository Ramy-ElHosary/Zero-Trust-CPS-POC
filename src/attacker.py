import numpy as np

RHO0 = 0.05         # initial infection probability for all nodes
STRENGTH_THR = 0.80  # minimum projection ratio to count as a successful FDI bypass
RANK_TOL = 1e-10


def step_worm(rho, B, beta=0.1, gamma=0.2):
    # SIS mean-field update (Feng & Hu 2023, eq. 4)
    pressure = B @ rho
    rho_new = rho + (1.0 - rho) * beta * pressure - rho * gamma
    return np.clip(rho_new, 0.0, 1.0)


def sample_compromise(rho, latched, rng):
    # draw Bernoulli(rho) hits; once compromised a node stays compromised
    hits = (rng.random(rho.shape) < rho).astype(float)
    return np.maximum(latched, hits)


def generate_fdi_targets(H, n_samples=500, rng=None):
    if rng is None:
        rng = np.random.default_rng(42)
    n_states = H.shape[1]
    return rng.uniform(-0.1, 0.1, size=(n_samples, n_states))


def _feasible_projector(H, mask):
    # projector onto state directions that only affect measurements where mask==1
    # (the null space of H restricted to unmasked rows)
    n = H.shape[1]
    unmasked = np.where(mask == 0)[0]
    if unmasked.size == 0:
        return np.eye(n)
    H_unc = H[unmasked, :]
    _, s, vt = np.linalg.svd(H_unc, full_matrices=True)
    rank = int(np.sum(s > RANK_TOL))
    null_basis = vt[rank:].T
    if null_basis.shape[1] == 0:
        return np.zeros((n, n))
    return null_basis @ null_basis.T


# Actions with gamma >= this value allow the attacker to inject through that node.
# "full" (gamma=1.0) is the only one that passes; anything more restrictive blocks injection.
_GAMMA_A = {"full": 1.0, "restricted": 0.5, "read_only": 0.2, "safe_mode": 0.1, "deny": 0.0}
_GAMMA_MIN = 0.6


def bypass_prob(H, A, latched, fdi_targets, actions):
    # a measurement is injectable only if its node is latched AND has full access
    injectable = np.array([
        latched[i] if _GAMMA_A[actions[i]] >= _GAMMA_MIN else 0.0
        for i in range(len(actions))
    ])
    mask = (A @ injectable > 0).astype(float)
    P = _feasible_projector(H, mask)

    a_target = fdi_targets @ H.T
    a_feasible = (fdi_targets @ P.T) @ H.T
    n_target = np.linalg.norm(a_target, axis=1)
    n_feasible = np.linalg.norm(a_feasible, axis=1)
    # avoid division by zero for the rare zero-norm target
    n_target = np.where(n_target == 0.0, 1.0, n_target)
    ratio = n_feasible / n_target
    return float(np.mean(ratio >= STRENGTH_THR))
