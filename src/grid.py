import numpy as np
import pandapower as pp
import pandapower.networks as pn

# PYPOWER branch matrix column indices (0-based)
_F_BUS = 0
_T_BUS = 1
_BR_X = 3
_TAP = 8

N_STATES = 29  # 30-bus grid minus the slack bus


def load_grid():
    net = pn.case_ieee30()
    pp.rundcpp(net)
    return net


def build_H(net):
    branch = net._ppc["branch"]
    bus_lookup = net._pd2ppc_lookups["bus"]

    line_start, line_end = net._pd2ppc_lookups["branch"]["line"]
    trafo_range = net._pd2ppc_lookups["branch"].get("trafo")
    trafo_end = trafo_range[1] if trafo_range is not None else line_end
    branch_rows = np.arange(line_start, trafo_end)

    slack_ppc = int(bus_lookup[net.ext_grid.bus.iloc[0]])
    all_buses = sorted(int(b) for b in np.unique(bus_lookup))
    non_slack = [b for b in all_buses if b != slack_ppc]
    state_index = {bus: col for col, bus in enumerate(non_slack)}

    m = len(branch_rows)
    H = np.zeros((m, N_STATES), dtype=float)
    for row, k in enumerate(branch_rows):
        i = int(branch[k, _F_BUS].real)
        j = int(branch[k, _T_BUS].real)
        x = float(branch[k, _BR_X].real)
        tap = float(branch[k, _TAP].real)
        if tap == 0.0:
            tap = 1.0
        # transformers use P_ij = (theta_i - theta_j) / (x * tap)
        b = 1.0 / (x * tap)
        if i != slack_ppc:
            H[row, state_index[i]] += b
        if j != slack_ppc:
            H[row, state_index[j]] -= b

    return H
