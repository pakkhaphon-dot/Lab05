"""Plot J1–J6 validation cases on the JFET transfer curve with Q-points."""

import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, "src")
from jfet_model import transfer_curve
from self_bias import solve_self_bias

IDSS = 8.0   # mA
VP = -4.0    # V
VDD_VALID, VDD_LOW = 15.0, 6.0
RD, RS = 2.0, 1.0  # kOhm

rows = transfer_curve(IDSS, VP, points=161)
vgs = [r[0] for r in rows]
id_current = [r[1] for r in rows]

q4 = solve_self_bias(VDD_VALID, RD, RS, IDSS, VP)
q5 = solve_self_bias(VDD_LOW, RD, RS, IDSS, VP)

plt.figure(figsize=(9.5, 6))
plt.plot(vgs, id_current, color="#07766e", lw=2.5,
         label=f"Shockley transfer (IDSS={IDSS} mA, VP={VP} V)")

# Transfer-model cases J1–J3
plt.scatter([0, VP, -2], [IDSS, 0, IDSS * (1 - (-2) / VP) ** 2],
            s=85, c="#125e8d", zorder=5, label="J1–J3 (transfer checks)")
for label, x, y in [("J1 (0 V, 8 mA)", 0, IDSS),
                    ("J2 (VP, 0 mA)", VP, 0),
                    ("J3 (-2 V, 2 mA)", -2, 2.0)]:
    plt.annotate(label, (x, y), xytext=(6, 8 if y else 10),
                 textcoords="offset points", fontsize=9, color="#125e8d")

# Self-bias Q-points J4 and J5 (same VGSQ/IDQ; different VDD -> different region)
plt.scatter([q4["VGSQ_V"]], [q4["IDQ_mA"]], s=150, marker="o",
            c="#a65a2c", edgecolors="white", linewidths=1.5, zorder=6,
            label="J4 Q-point (VDD=15 V, VALID)")
plt.annotate("J4 Q: IDQ=2.0 mA, VGSQ=-2.0 V\nVDSQ=9.0 V >= 2.0 V (VALID)",
             (q4["VGSQ_V"], q4["IDQ_mA"]), xytext=(18, -48),
             textcoords="offset points", fontsize=9, color="#74421e",
             arrowprops=dict(arrowstyle="->", color="#a65a2c"))

plt.scatter([q5["VGSQ_V"]], [q5["IDQ_mA"]], s=220, marker="X",
            c="#c62828", edgecolors="white", linewidths=1.5, zorder=7,
            label="J5 Q (VDD=6 V, WARNING)")
plt.annotate("J5: VDSQ=0.0 V < 2.0 V\nWARNING: model not applicable",
             (q5["VGSQ_V"], q5["IDQ_mA"]), xytext=(18, 30),
             textcoords="offset points", fontsize=9, color="#c62828",
             arrowprops=dict(arrowstyle="->", color="#c62828"))

# J6 lies outside the model range (VGS > 0) — show as rejected point
plt.scatter([1.0], [IDSS], s=110, marker="x", c="#777777", zorder=5,
            label="J6 (VGS>0, rejected)")
plt.axvspan(0.05, 1.25, color="#eeeeee", alpha=0.7)
plt.annotate("J6: VGS>0\nout of model range", (1.0, IDSS),
             xytext=(-8, 24), textcoords="offset points", ha="right",
             fontsize=9, color="#555555")

plt.axvline(VP, color="#a7c6c3", ls="--", lw=1)
plt.axhline(0, color="#a7c6c3", lw=1)
plt.xlabel("VGS (V)")
plt.ylabel("ID (mA)")
plt.title("JFET Transfer Curve with J1–J6 Validation Cases and Q-point")
plt.xlim(VP - 0.6, 1.35)
plt.ylim(-0.4, IDSS + 1.6)
plt.grid(True, alpha=0.25)
plt.legend(loc="upper left", fontsize=8.5)
plt.tight_layout()
plt.savefig("outputs/validation_cases.png", dpi=140)
print("saved outputs/validation_cases.png")
