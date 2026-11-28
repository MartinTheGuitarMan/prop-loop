"""D4 (proposals/09): ROUGH mass and length estimate for the best ducted design of D3 (`data/validation/duct-d3.json`, seed 1).
An ESTIMATE from stated assumptions, not a mass model and not validated. Pass rule fixed before computing: total of rotor + duct + struts +
transmission + motor, with +30% contingency on everything except the motor, at most 60 kg (R4), and axial length at most 1.2 m (R12)."""
import json
import math
from pathlib import Path

root = Path(__file__).resolve().parents[1]
d3 = json.loads((root / "data" / "validation" / "duct-d3.json").read_text())["ducted"]
v, b = d3["best_design"], d3["best"]

R = v["rotor_diameter"] / 2
sigma, nb, hub = v["sigma"], v["n_blades"], v["hub_ratio"]
chords = [v[f"c{k}"] * R for k in range(1, 5)]
c_mean = sum(chords) / 4
span = R * (1 - hub)
P_shaft, rpm = b["p_shaft"], b["rpm"]
torque = P_shaft / (rpm * 2 * math.pi / 60)

# --- assumptions (all rough, all stated) ---
RHO_CFRP = 1600.0                 # kg/m3
SKIN_BLADE = 0.0012               # m, laminate on the blade shell (low tip speed, centrifugal load is small)
BLADE_OVERHEAD = 1.4              # spar, foam, root fitting
HUB_BASE = 1.5                    # kg, hub plate and motor adapter
ROOT_CLAMP = 0.25                 # kg per blade
DUCT_L_OVER_D = 0.40              # duct chord / rotor diameter (NASA ducts used 0.25 to 0.69)
DUCT_AREAL = 1.85                 # kg/m2, CFRP skins 2 x 0.5 mm plus 5 mm foam core
DUCT_OVERHEAD = 1.45              # lip, stiffening rings (tip clearance wants a stiff duct), mounts
N_STRUTS, STRUT_KG_PER_M, STRUT_FITTINGS = 6, 0.5, 0.3
CONTINGENCY = 1.30
MOTORS = {"EMRAX 228": (13.5, 130.0, 0.086), "EMRAX 268": (22.3, 226.0, 0.094), "EMRAX 348": (43.9, 396.0, 0.110)}  # kg, continuous Nm, length m
MOTOR_DIAM = {"EMRAX 228": 0.228, "EMRAX 268": 0.268, "EMRAX 348": 0.348}

# direct drive: the smallest motor whose continuous torque covers the hover torque with 15% margin
motor = next((m for m, (kg, nm, ln) in MOTORS.items() if nm >= 1.15 * torque), None)
m_motor, _, motor_len = MOTORS[motor]
blades = nb * (2.05 * c_mean * span * SKIN_BLADE * RHO_CFRP * BLADE_OVERHEAD + ROOT_CLAMP)
hub_mass = HUB_BASE
d_exit = 2 * R * math.sqrt(sigma)
d_duct = 0.5 * (2 * R + d_exit)
L_duct = DUCT_L_OVER_D * 2 * R
duct = math.pi * d_duct * L_duct * DUCT_AREAL * DUCT_OVERHEAD
strut_len = 0.5 * (d_exit - MOTOR_DIAM[motor])
struts = N_STRUTS * (strut_len * STRUT_KG_PER_M + STRUT_FITTINGS)
non_motor = blades + hub_mass + duct + struts
total = m_motor + non_motor * CONTINGENCY
length = L_duct + 0.10            # duct chord plus fairing tail; motor sits at the rotor plane inside the centrebody
hub_fit = hub * 2 * R >= MOTOR_DIAM[motor]

out = {"design": {"rotor_diameter_m": round(2 * R, 3), "sigma": round(sigma, 3), "blades": nb, "hub_ratio": round(hub, 3),
                  "shaft_power_w": round(P_shaft), "rpm": round(rpm), "hover_torque_nm": round(torque, 1)},
       "motor": {"choice": motor, "mass_kg": m_motor, "fits_in_designs_hub": hub_fit, "hub_diameter_m": round(hub * 2 * R, 3), "motor_diameter_m": MOTOR_DIAM[motor]},
       "mass_kg": {"motor": m_motor, "blades": round(blades, 2), "hub": hub_mass, "duct": round(duct, 2), "struts": round(struts, 2),
                   "transmission": 0.0, "non_motor_before_contingency": round(non_motor, 2), "total_with_30pct_contingency": round(total, 1)},
       "length_m": round(length, 2), "duct_exit_diameter_m": round(d_exit, 3), "duct_chord_m": round(L_duct, 3),
       "r4_pass_60kg": total <= 60.0, "r12_pass_1p2m": length <= 1.2}
(root / "data" / "validation" / "duct-d4.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
