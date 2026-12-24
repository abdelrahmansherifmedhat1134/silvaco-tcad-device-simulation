import os
import re
import numpy as np
import matplotlib.pyplot as plt

os.makedirs("figures", exist_ok=True)
plt.rcParams.update({"font.size": 10.5, "axes.grid": True, "grid.alpha": 0.3})

# ==============================================================================
# 1. ROBUST PARSER FOR SILVACO ATLAS dark.log
# ==============================================================================
def load_dark_log(filename="dark.log"):
    rows = []
    with open(filename, "r") as f:
        for line in f:
            s = line.strip()
            if s.startswith("d "):
                rows.append([float(v) for v in s.split()[1:]])

    data = np.array(rows)
    if data.size == 0:
        raise RuntimeError(f"No data rows ('d ...') found in {filename}.")

    # 1. Find the voltage column sweeping 0 -> ~0.75 V
    v_idx = None
    for c in range(data.shape[1]):
        if np.isclose(data[0, c], 0.0, atol=1e-3) and 0.65 <= data[-1, c] <= 0.80:
            v_idx = c
            break
    if v_idx is None:
        raise RuntimeError("Could not locate the 0 -> 0.75 V sweep column in dark.log.")

    V = data[:, v_idx]
    idx_030 = np.argmin(np.abs(V - 0.30))
    idx_055 = np.argmin(np.abs(V - 0.55))

    # 2. Find the diode current column (grows exponentially from <1e-5 at 0.30 V to ~0.03 at 0.55 V)
    i_idx = None
    for c in range(data.shape[1]):
        if c == v_idx:
            continue
        val_030 = abs(data[idx_030, c])
        val_055 = abs(data[idx_055, c])
        if 1e-9 < val_030 < 1e-4 and 1e-3 < val_055 < 1.0:
            i_idx = c
            break

    if i_idx is None:
        raise RuntimeError("Could not locate the diode current column in dark.log.")

    print(f"Detected columns in {filename}: V_idx={v_idx}, I_idx={i_idx}")
    return V, np.abs(data[:, i_idx])
    col_names = []
    rows = []
    with open(filename, "r") as f:
        for line in f:
            s = line.strip()
            # Silvaco ASCII log column names often appear on 'n' or 'p' lines
            if s.startswith("n "):
                # Extract quoted or space-separated names
                quoted = re.findall(r'"([^"]+)"', s)
                if quoted:
                    col_names.extend(quoted)
                else:
                    col_names.extend(s.split()[1:])
            elif s.startswith("p "):
                parts = s.split()[2:]
                if parts and not parts[0].isdigit():
                    col_names.extend(parts)
            elif s.startswith("d "):
                vals = [float(v) for v in s.split()[1:]]
                rows.append(vals)

    data = np.array(rows)
    if data.size == 0:
        raise RuntimeError(f"No data rows ('d ...') found in {filename}.")

    # Locate Anode Voltage and Anode Current columns
    v_idx, i_idx = None, None
    for idx, name in enumerate(col_names):
        low = name.lower()
        if "anode" in low and ("volt" in low or low.startswith("v")):
            v_idx = idx
        if "anode" in low and ("curr" in low or low.startswith("i")):
            i_idx = idx

    # Fallback: pick the column sweeping 0 -> 0.75 V and the largest-magnitude current column
    if v_idx is None:
        for c in range(data.shape[1]):
            if np.isclose(data[0, c], 0.0, atol=1e-3) and 0.65 <= data[-1, c] <= 0.80:
                v_idx = c
                break
    if v_idx is None:
        v_idx = 0

    if i_idx is None:
        # In dark forward bias, anode current grows exponentially to ~1e-2 - 1e1 A/cm^2 at 0.75 V
        candidates = [c for c in range(data.shape[1]) if c != v_idx]
        i_idx = max(candidates, key=lambda c: np.max(np.abs(data[:, c])))

    print(f"Detected columns in {filename}: V_idx={v_idx}, I_idx={i_idx}")
    if col_names:
        print(f"Column names: {col_names}")
    return data[:, v_idx], np.abs(data[:, i_idx])

# ==============================================================================
# 2. DARK J-V (LINEAR & SEMI-LOG) + J0 AND IDEALITY FACTOR n EXTRACTION
# ==============================================================================
V_dk, J_dk = load_dark_log("dark.log")

# Fit ln(J) = ln(J0) + (q / (n*k*T)) * V in the clean exponential region (0.25 - 0.45 V)
Vt = 0.025852  # kT/q at 300 K
mask = (V_dk >= 0.25) & (V_dk <= 0.45) & (J_dk > 0)
slope, intercept = np.polyfit(V_dk[mask], np.log(J_dk[mask]), 1)

J0_sim = np.exp(intercept)
n_sim = 1.0 / (slope * Vt)
J0_theory = 1.935e-11
err_J0 = 100.0 * (J0_theory - J0_sim) / J0_sim

print("\n================ DARK J-V EXTRACTION ================")
print(f"Simulated J0  = {J0_sim:.4e} A/cm^2")
print(f"Theory J0     = {J0_theory:.4e} A/cm^2  (% diff = {err_J0:+.2f}%)")
print(f"Ideality n    = {n_sim:.4f}")
print("=====================================================\n")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6))

# Linear Dark J-V
ax1.plot(V_dk, J_dk * 1e3, "b-", lw=2.2)
ax1.set_xlim(0, 0.65)
ax1.set_ylim(0, 50)
ax1.set_xlabel("Voltage V (V)")
ax1.set_ylabel("Dark Current Density |J| (mA/cm²)")
ax1.set_title("Dark J–V Characteristic (Linear Scale)")

# Semi-Log Dark J-V + Exponential Fit
pos = (V_dk > 0.02) & (J_dk > 0)
ax2.semilogy(V_dk[pos], J_dk[pos], "bo", ms=3.5, label="ATLAS dark.log")
V_fit = np.linspace(0.0, 0.60, 200)
J_fit = J0_sim * np.exp(V_fit / (n_sim * Vt))
ax2.semilogy(V_fit, J_fit, "r--", lw=2.0,
             label=f"Fit (0.25–0.45 V):\n$J_0$ = {J0_sim:.3e} A/cm²\n$n$ = {n_sim:.3f}")
ax2.set_xlim(0, 0.70)
ax2.set_ylim(1e-12, 1e1)
ax2.set_xlabel("Voltage V (V)")
ax2.set_ylabel("Dark Current Density |J| (A/cm²)")
ax2.set_title("Dark J–V Characteristic (Semi-Log Scale)")
ax2.legend(loc="lower right")

fig.tight_layout()
plt.savefig("figures/04c_dark_jv_lin_log.png", dpi=300)
plt.close()

# ==============================================================================
# 3. FULL RUN 9 DESIGN SWEEP GRID (Jsc, Voc, FF, Eff vs tau_base, W_B, W_E)
# ==============================================================================
sweeps = [
    (
        r"Base Lifetime $\tau_{base}$ (s)",
        [1e-7, 1e-6, 1e-5, 1e-4],
        True,
        [24.926, 29.5238, 31.9188, 32.3706],
        [0.511031, 0.546188, 0.572060, 0.579566],
        [79.53, 81.18, 82.01, 82.22],
        [10.13, 13.09, 14.98, 15.43],
    ),
    (
        r"Base Thickness $W_B$ (µm)",
        [50, 100, 200, 300],
        False,
        [27.3409, 29.0134, 29.5238, 29.5628],
        [0.535395, 0.544305, 0.546188, 0.546265],
        [80.97, 81.17, 81.18, 81.11],
        [11.85, 12.82, 13.09, 13.10],
    ),
    (
        r"Emitter Depth $W_E$ (µm)",
        [0.1, 0.3, 1.0],
        False,
        [31.6981, 29.5238, 25.2480],
        [0.547451, 0.546188, 0.542303],
        [81.21, 81.18, 81.11],
        [14.09, 13.09, 11.11],
    ),
]

metrics_meta = [
    ("Jsc (mA/cm²)", "#1f77b4", "o"),
    ("Voc (V)", "#d62728", "s"),
    ("Fill Factor (%)", "#2ca02c", "^"),
    ("Efficiency η (%)", "#ff7f0e", "D"),
]

fig, axes = plt.subplots(4, 3, figsize=(13.5, 11.5))
for col_idx, (xlabel, xvals, is_log, jsc, voc, ff, eff) in enumerate(sweeps):
    y_series = [jsc, voc, ff, eff]
    for row_idx, (ylabel, color, marker) in enumerate(metrics_meta):
        ax = axes[row_idx, col_idx]
        if is_log:
            ax.semilogx(xvals, y_series[row_idx], color=color, marker=marker, lw=2, ms=6)
        else:
            ax.plot(xvals, y_series[row_idx], color=color, marker=marker, lw=2, ms=6)
        if col_idx == 0:
            ax.set_ylabel(ylabel, fontweight="bold")
        if row_idx == 0:
            ax.set_title(xlabel, fontweight="bold")
        if row_idx == 3:
            ax.set_xlabel(xlabel)

fig.suptitle("Run 9: Complete Parametric Design Sweeps (AM1.5G, 300 K)", fontsize=14, fontweight="bold", y=0.995)
fig.tight_layout()
plt.savefig("figures/09_design_sweeps_full.png", dpi=300, bbox_inches="tight")
plt.close()

print("Saved figures/04c_dark_jv_lin_log.png and figures/09_design_sweeps_full.png")