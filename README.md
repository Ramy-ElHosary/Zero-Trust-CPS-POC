# Zero Trust for Cyber-Physical Systems

A prototype that shows how Zero Trust Architecture (ZTA) can protect a power grid from
cyber attacks, and why the standard binary allow/deny model is not enough when physical
safety is also a concern.

---

## What is Zero Trust Architecture

Traditional network security assumes that anything inside the network perimeter can be
trusted. That assumption breaks down in industrial systems where devices get compromised
over time. Zero Trust replaces it with a simpler rule: trust nothing by default, and
verify every access request before granting it.

In practice this means each device is assigned a trust score based on its current state.
A device that shows signs of infection gets reduced access. One that is fully healthy gets
full access. The access decision is made per request, not set once at login.

The simplest version of ZTA is binary: full access if trust is above a threshold, deny
everything if trust is below it.

---

## The gap in standard ZT for industrial systems

Binary ZT works well in IT environments where blocking a compromised node is always the
right move. Industrial systems are different. A power grid sensor is both a security risk
(the attacker might inject false data through it) and a safety asset (the operator needs
its readings to monitor the grid). Denying a compromised sensor blocks the attack but also
blinds the operator.

This is the safety-aware gap: standard ZT makes a binary choice that ignores the physical
consequence of blocking a device. The question is whether we can block the attack vector
while keeping the measurement visible to the operator.

The answer is yes, by replacing the binary choice with a five-level access model:

| Action | What it allows | Blocks injection? | Keeps measurement? |
|---|---|---|---|
| full | read and write | no | yes |
| restricted | read and write (limited) | yes | yes (50%) |
| read_only | read only | yes | yes (20%) |
| safe_mode | read with minimal footprint | yes | yes (10%) |
| deny | nothing | yes | no |

A compromised sensor can be dropped to read_only: the attacker can no longer inject
false data (write access removed), but the operator still sees the reading. The standard
binary model would deny it entirely, losing the measurement.

---

## This prototype

We model the problem using the IEEE 30-bus power system as the physical layer and a
55-node infection graph as the cyber layer, following the setup from Feng & Hu (2023).

The attack model has two parts:

1. A worm spreads through the 55-node network using SIS (susceptible-infected-susceptible)
   dynamics. Each infected node has a probability of being fully compromised each time step,
   and once compromised it stays that way.

2. A false data injection (FDI) attacker targets the power state estimation. If enough
   sensor nodes are compromised and have full access, the attacker can inject undetectable
   false measurements. The bypass probability `pa` measures how often this succeeds.

We compare three policies over 40 time steps:

- **No defense**: all nodes keep full access regardless of infection state
- **Standard ZT**: binary allow/deny at a trust threshold of 0.5
- **Safety-aware ZT**: five-level policy that avoids full deny on sensor nodes

The key metric besides `pa` is observability: the fraction of power measurements still
available to the operator after the policy is applied.

No ML is used. The policy is a deterministic function of the node's trust score.

---

## How to run

```bash
pip install -r requirements.txt
python demo.py
```

The script prints a summary table and saves `comparison.png` with two plots: bypass
probability and observability over time for all three policies.

Expected output (numbers may vary slightly with different random seeds):

```
Policy                  Avg bypass prob  Avg observability
----------------------------------------------------------
No defense                       0.6026             1.0000
Standard ZT                      0.0925             0.7159
Safety-aware ZT                  0.0925             0.8471
```

Both ZT policies cut the attack bypass rate by about 85% compared to no defense. The
difference is in observability: standard ZT achieves this by denying access to untrusted
sensors (losing those measurements), while the safety-aware policy uses restricted/read-only
access instead (measurements remain visible, just write-locked). That 13-percentage-point
observability gap is the gap this work addresses.
