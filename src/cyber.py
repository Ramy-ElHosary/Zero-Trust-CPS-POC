import numpy as np

# Edge list from the 55-node cyber infection graph (1-indexed as in the paper).
# Read from Fig. 5 of Feng & Hu (2023), treated as approximate.
_EDGES = [
    (1,21),(1,22),(2,3),(2,22),(3,18),(4,5),(4,6),(4,14),(5,7),(6,7),(6,14),
    (7,8),(8,9),(8,10),(9,12),(10,11),(11,12),(11,13),(13,53),(14,15),(14,18),
    (15,16),(15,17),(16,17),(16,52),(16,53),(17,19),(17,43),(18,20),(19,27),
    (19,38),(19,39),(19,43),(20,24),(20,26),(21,23),(22,23),(23,24),(24,25),
    (24,26),(25,29),(26,27),(26,29),(27,28),(28,32),(28,35),(29,30),(30,31),
    (31,32),(31,33),(32,35),(33,34),(34,35),(34,36),(35,36),(36,46),(37,42),
    (37,46),(38,39),(38,40),(39,40),(39,41),(40,41),(40,42),(41,43),(41,44),
    (42,45),(43,52),(44,45),(44,50),(44,51),(44,54),(45,47),(45,48),(46,47),
    (47,48),(48,49),(49,51),(50,51),(50,54),(52,54),(53,55),(54,55),
]

N_NODES = 55
N_SENSORS = 30  # first 30 nodes are physical measurement sensors


def build_B():
    B = np.zeros((N_NODES, N_NODES), dtype=float)
    for u, v in _EDGES:
        B[u - 1, v - 1] = 1.0
        B[v - 1, u - 1] = 1.0
    return B


def build_A(n_meas):
    A = np.zeros((n_meas, N_NODES), dtype=float)
    for m in range(n_meas):
        # round-robin assignment: each measurement maps to one sensor node
        node = m % N_SENSORS
        A[m, node] = 1.0
    return A


def sensor_nodes():
    return list(range(N_SENSORS))
