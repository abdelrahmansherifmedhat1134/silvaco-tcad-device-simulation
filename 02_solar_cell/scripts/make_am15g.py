import csv

input_csv = "ASTMG173.csv"
output_spec = "am15g.spec"

wavelengths_um = []
irradiance_w_cm2_um = []

with open(input_csv, mode="r", encoding="utf-8-sig") as f:
    reader = csv.reader(f)
    for row in reader:
        if len(row) < 3:
            continue
        try:
            # Col 0: Wavelength (nm), Col 2: Global Tilt AM1.5G (W/m^2/nm)
            wl_nm = float(row[0].strip())
            am15g_w_m2_nm = float(row[2].strip())

            # nm -> um (/ 1000) and W/(m^2*nm) -> W/(cm^2*um) (* 0.1)
            wavelengths_um.append(wl_nm / 1000.0)
            irradiance_w_cm2_um.append(am15g_w_m2_nm * 0.1)
        except ValueError:
            continue

# Trapezoidal integration in pure Python (convert W/cm^2 -> W/m^2 via * 10000)
total_irradiance_w_m2 = sum(
    0.5 * (irradiance_w_cm2_um[i] + irradiance_w_cm2_um[i + 1]) * 10000.0
    * (wavelengths_um[i + 1] - wavelengths_um[i])
    for i in range(len(wavelengths_um) - 1)
)

with open(output_spec, mode="w") as out:
    out.write(f"{len(wavelengths_um)}\n")
    for w, irr in zip(wavelengths_um, irradiance_w_cm2_um):
        out.write(f"{w:.6f}  {irr:.8e}\n")

print(f"Generated {output_spec} with {len(wavelengths_um)} points.")
print(f"Wavelength range: {wavelengths_um[0]:.4f} um to {wavelengths_um[-1]:.4f} um")
print(f"Integrated AM1.5G Irradiance: {total_irradiance_w_m2:.2f} W/m^2")