import os
import numpy as np
import matplotlib.pyplot as plt

os.makedirs("figures", exist_ok=True)
plt.rcParams.update({"font.size": 11, "axes.grid": True, "grid.alpha": 0.3})

# ==============================================================================
# HELPERS: Read Silvaco .dat (extract) and .log files
# ==============================================================================
def load_dat(filename):
    """Reads 2-column Silvaco extract .dat files, skipping text headers."""
    xs, ys = [], []
    with open(filename, "r") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 2:
                try:
                    xs.append(float(parts[0]))
                    ys.append(float(parts[1]))
                except ValueError:
                    continue
    return np.array(xs), np.array(ys)

def load_silvaco_log(filename):
    """Extracts (anode voltage, anode current) from a standard ATLAS .log file."""
    cols, data = [], []
    with open(filename, "r") as f:
        for line in f:
            s = line.strip()
            if s.startswith("p "):
                cols = s.split()[2:]  # column names
            elif s.startswith("d "):
                vals = [float(v) for v in s.split()[1:]]
                data.append(vals)
    data = np.array(data)
    # Fallback column indices if header format differs
    v_idx, i_idx = 0, 1
    for idx, name in enumerate(cols):
        if "anode" in name.lower() and "v" in name.lower():
            v_idx = idx
        if "anode" in name.lower() and "i" in name.lower():
            i_idx = idx
    return data[:, v_idx], data[:, i_idx]

# ==============================================================================
# 1. INPUT SPECTRUM: AM1.5G + Egypt (Cairo Summer & Winter)
# ==============================================================================
spec = np.loadtxt("am15g.spec", skiprows=1)
lam_s, E_am15 = spec[:, 0], spec[:, 1]  # um, W/cm^2/um

plt.figure(figsize=(8, 4.8))
plt.plot(lam_s, E_am15, label="Standard AM1.5G (1.00 sun)", lw=1.8)
plt.plot(lam_s, E_am15 * 1.07, "--", label="Cairo Summer Noon (1.07 sun)", lw=1.4)
plt.plot(lam_s, E_am15 * 0.96, ":", label="Cairo Winter Noon (0.96 sun)", lw=1.6)
plt.xlim(0.28, 2.5)
plt.xlabel("Wavelength (µm)")
plt.ylabel("Spectral Irradiance (W/cm²/µm)")
plt.title("Solar Spectrum: Standard AM1.5G vs. Cairo Cases")
plt.legend()
plt.tight_layout()
plt.savefig("figures/01_spectrum.png", dpi=300)
plt.close()

# ==============================================================================
# 2. SILICON OPTICS: Absorption Coefficient alpha(lambda) & Depth 1/alpha
# ==============================================================================
nk = np.loadtxt("si_nk.txt", skiprows=1)
lam_nk, n_si, k_si = nk[:, 0], nk[:, 1], nk[:, 2]
alpha_cm = 4 * np.pi * k_si / (lam_nk * 1e-4)  # cm^-1
alpha_cm = np.maximum(alpha_cm, 1e-6)
depth_um = (1.0 / alpha_cm) * 1e4              # um

fig, ax1 = plt.subplots(figsize=(8, 4.8))
ax1.semilogy(lam_nk, alpha_cm, "b-", lw=2, label=r"$\alpha(\lambda)$ [cm$^{-1}$]")
ax1.set_xlabel("Wavelength (µm)")
ax1.set_ylabel(r"Absorption Coefficient $\alpha$ (cm$^{-1}$)", color="b")
ax1.set_xlim(0.3, 1.2)

ax2 = ax1.twinx()
ax2.semilogy(lam_nk, depth_um, "r--", lw=2, label=r"Absorption Depth $1/\alpha$ [µm]")
ax2.set_ylabel(r"Absorption Depth $1/\alpha$ (µm)", color="r")
ax2.grid(False)
plt.title("Silicon Optical Absorption Coefficient & Penetration Depth")
fig.tight_layout()
plt.savefig("figures/02_alpha_depth.png", dpi=300)
plt.close()

# ==============================================================================
# 3. GENERATION RATE G(x) vs. DEPTH (Analytical match to Run 5)
# ==============================================================================
h, c = 6.626e-34, 3.0e8
x_um = np.linspace(0, 200, 1000)
x_cm = x_um * 1e-4

plt.figure(figsize=(8, 4.8))
for lam_target in [0.40, 0.60, 0.80, 1.00]:
    n_val = np.interp(lam_target, lam_nk, n_si)
    k_val = np.interp(lam_target, lam_nk, k_si)
    R_val = ((n_val - 1)**2 + k_val**2) / ((n_val + 1)**2 + k_val**2)
    a_val = 4 * np.pi * k_val / (lam_target * 1e-4)  # cm^-1
    phi = (1.0 * (lam_target * 1e-6)) / (h * c)      # photons/cm^2/s for P=1 W/cm^2
    G_x = (1 - R_val) * phi * a_val * np.exp(-a_val * x_cm)
    plt.semilogy(x_um, G_x, lw=2, label=f"λ = {lam_target:.2f} µm (1/α = {1e4/a_val:.1f} µm)")

plt.xlim(0, 200)
plt.ylim(1e14, 1e24)
plt.xlabel("Depth x (µm)")
plt.ylabel(r"Generation Rate G(x) (cm$^{-3}$ s$^{-1}$)")
plt.title("Monochromatic Photogeneration Profile G(x) at P = 1 W/cm²")
plt.legend()
plt.tight_layout()
plt.savefig("figures/03_generation_Gx.png", dpi=300)
plt.close()

# ==============================================================================
# 4. TERMINAL PERFORMANCE: J-V, P-V with MPP, and Superposition Check
# ==============================================================================
v_jv, j_jv = load_dat("jv.dat")
v_pv, p_pv = load_dat("pv.dat")

fig, ax1 = plt.subplots(figsize=(8, 4.8))
ax1.plot(v_jv, j_jv * 1e3, "b-", lw=2.2, label="Illuminated J–V (1 sun)")
ax1.axhline(0, color="k", lw=0.8)
ax1.set_xlabel("Voltage V (V)")
ax1.set_ylabel("Current Density J (mA/cm²)", color="b")
ax1.set_xlim(0, 0.60)
ax1.set_ylim(-5, 35)

ax2 = ax1.twinx()
ax2.plot(v_pv, p_pv * 1e3, "r--", lw=2, label="Power Density P–V")
ax2.plot(0.470, 13.09, "ro", ms=8, label="MPP (0.470 V, 13.09 mW/cm²)")
ax2.set_ylabel("Power Density P (mW/cm²)", color="r")
ax2.set_ylim(-2, 16)
ax2.grid(False)
plt.title("Baseline Illuminated J–V and P–V Characteristics (AM1.5G, 300 K)")
fig.legend(loc="lower left", bbox_to_anchor=(0.13, 0.16))
fig.tight_layout()
plt.savefig("figures/04_jv_pv_mpp.png", dpi=300)
plt.close()

# Superposition check (if dark.log parses cleanly)
try:
    v_dk, i_dk = load_silvaco_log("dark.log")
    j_shifted = 0.0295238 - i_dk  # J_L - J_dark (flipped to 1st quadrant)
    plt.figure(figsize=(8, 4.8))
    plt.plot(v_jv, j_jv * 1e3, "b-", lw=2.5, label="Illuminated J–V (ATLAS)")
    plt.plot(v_dk, j_shifted * 1e3, "r--", lw=2, label=r"Superposition ($J_{sc} - J_{dark}$)")
    plt.xlim(0, 0.60)
    plt.ylim(-10, 35)
    plt.xlabel("Voltage V (V)")
    plt.ylabel("Current Density J (mA/cm²)")
    plt.title("Superposition Principle Verification")
    plt.legend()
    plt.tight_layout()
    plt.savefig("figures/04b_superposition.png", dpi=300)
    plt.close()
except Exception as e:
    print("Note: Skipped dark.log superposition plot:", e)

# ==============================================================================
# 5. SPECTRAL RESPONSE: EQE, IQE, and Reflection R(lambda)
# ==============================================================================
lam_e, eqe = load_dat("eqe.dat")
lam_i, iqe = load_dat("iqe.dat")
lam_r, refl = load_dat("refl.dat")
refl_pos = np.abs(refl)  # flip sign from ATLAS extract

plt.figure(figsize=(8, 4.8))
plt.plot(lam_e, eqe, "r-", lw=2.2, label="EQE")
plt.plot(lam_i, iqe, "g-", lw=2.2, label="IQE")
plt.plot(lam_r, refl_pos, "b--", lw=1.8, label="Reflection + Transmission (1 - avail/src)")
plt.xlim(0.30, 1.15)
plt.ylim(0, 1.05)
plt.xlabel("Wavelength (µm)")
plt.ylabel("Quantum Efficiency / Optical Loss")
plt.title("Spectral Response: EQE, IQE, and Optical Reflection (Bare Si)")
plt.legend()
plt.tight_layout()
plt.savefig("figures/05_spectral_qe.png", dpi=300)
plt.close()

# ==============================================================================
# 6. RUN 6: Intensity Sweep (Jsc vs. SUNS, Voc vs. ln(SUNS))
# ==============================================================================
suns = np.array([0.1, 0.2, 0.5, 1.0, 2.0])
jsc_6 = np.array([2.95093, 5.90218, 14.7579, 29.5238, 59.0797])  # mA/cm^2
voc_6 = np.array([0.486303, 0.504437, 0.528202, 0.546188, 0.564115])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
ax1.plot(suns, jsc_6, "bo-", lw=2)
ax1.set_xlabel("Light Intensity (SUNS)")
ax1.set_ylabel("Jsc (mA/cm²)")
ax1.set_title("Jsc vs. Light Intensity (Linear)")

ln_suns = np.log(suns)
slope, intercept = np.polyfit(ln_suns, voc_6, 1)
ax2.plot(ln_suns, voc_6, "rs", ms=7, label="ATLAS Data")
ax2.plot(ln_suns, slope * ln_suns + intercept, "k--",
         label=f"Fit: slope = {slope*1e3:.2f} mV (n = {slope/0.02585:.3f})")
ax2.set_xlabel("ln(Intensity)")
ax2.set_ylabel("Voc (V)")
ax2.set_title("Voc vs. ln(Intensity)")
ax2.legend()
fig.tight_layout()
plt.savefig("figures/06_intensity_sweep.png", dpi=300)
plt.close()

# ==============================================================================
# 7. RUN 7: Temperature Sweep (Voc, FF, Eff vs. T)
# ==============================================================================
T = np.array([280, 300, 320, 340, 360])
voc_7 = np.array([0.591377, 0.546188, 0.500520, 0.454329, 0.407645])
ff_7  = np.array([83.08, 81.18, 79.03, 76.66, 73.93])
eff_7 = np.array([14.5338, 13.0905, 11.6571, 10.2445, 8.8500])

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
ax1.plot(T, voc_7, "ro-", lw=2)
ax1.set_xlabel("Temperature (K)")
ax1.set_ylabel("Voc (V)")
ax1.set_title(r"Voc vs. Temperature ($dV_{oc}/dT \approx -2.30$ mV/K)")

ax2.plot(T, eff_7, "bs-", lw=2, label="Efficiency η (%)")
ax2.set_xlabel("Temperature (K)")
ax2.set_ylabel("Efficiency η (%)", color="b")
ax2b = ax2.twinx()
ax2b.plot(T, ff_7, "g^--", lw=2, label="Fill Factor (%)")
ax2b.set_ylabel("Fill Factor (%)", color="g")
ax2b.grid(False)
ax2.set_title("Efficiency & Fill Factor vs. Temperature")
fig.tight_layout()
plt.savefig("figures/07_temperature_sweep.png", dpi=300)
plt.close()

# ==============================================================================
# 8. RUN 8: Standard AM1.5G vs. Egypt (Cairo Summer & Winter)
# ==============================================================================
cases = ["Standard AM1.5G\n(1.00 sun, 300 K)", "Cairo Summer\n(1.07 sun, 330 K)", "Cairo Winter\n(0.96 sun, 300 K)"]
pmax_8 = [13.09, 11.77, 12.54]
eff_8  = [13.09, 11.00, 13.06]

x = np.arange(len(cases))
w = 0.35
fig, ax = plt.subplots(figsize=(8, 4.8))
ax.bar(x - w/2, pmax_8, w, label="Max Power Pmax (mW/cm²)", color="#2b7bba")
ax.bar(x + w/2, eff_8, w, label="Efficiency η (%)", color="#e67e22")
ax.set_xticks(x)
ax.set_xticklabels(cases)
ax.set_ylabel("Value")
ax.set_title("Standard AM1.5G vs. Cairo Operating Conditions")
ax.legend()
plt.tight_layout()
plt.savefig("figures/08_egypt_comparison.png", dpi=300)
plt.close()

# ==============================================================================
# 9. RUN 9: Design Sweeps (tau_base, W_B, W_E)
# ==============================================================================
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(13.5, 4.2))

# 9a-c: tau_base
tau_b = [1e-7, 1e-6, 1e-5, 1e-4]
eff_tau = [10.13, 13.09, 14.98, 15.43]
ax1.semilogx(tau_b, eff_tau, "bo-", lw=2)
ax1.set_xlabel(r"Base Lifetime $\tau_{base}$ (s)")
ax1.set_ylabel("Efficiency η (%)")
ax1.set_title(r"Effect of $\tau_{base}$")

# 9d-f: W_B
wb = [50, 100, 200, 300]
eff_wb = [11.85, 12.82, 13.09, 13.10]
ax2.plot(wb, eff_wb, "gs-", lw=2)
ax2.set_xlabel(r"Base Thickness $W_B$ (µm)")
ax2.set_ylabel("Efficiency η (%)")
ax2.set_title(r"Effect of $W_B$")

# 9g-h: W_E
we = [0.1, 0.3, 1.0]
eff_we = [14.09, 13.09, 11.11]
ax3.plot(we, eff_we, "r^-", lw=2)
ax3.set_xlabel(r"Emitter Depth $W_E$ (µm)")
ax3.set_ylabel("Efficiency η (%)")
ax3.set_title(r"Effect of $W_E$")

fig.suptitle("Run 9: Single-Parameter Design Sweeps (AM1.5G, 300 K)", y=1.02)
fig.tight_layout()
plt.savefig("figures/09_design_sweeps.png", dpi=300, bbox_inches="tight")
plt.close()

print("Done! All Part D figures saved to ./figures/")