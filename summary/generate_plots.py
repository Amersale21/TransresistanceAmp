"""
Generate Bode plot (frequency response) and linearity plot (gain vs input amplitude)
from the transresistance amplifier measurement data.
"""
import matplotlib.pyplot as plt
import numpy as np

# ---------- Style: clean, professional, GitHub-friendly ----------
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "axes.edgecolor": "#333333",
    "axes.linewidth": 1.0,
    "axes.grid": True,
    "grid.color": "#dddddd",
    "grid.linewidth": 0.7,
    "xtick.color": "#333333",
    "ytick.color": "#333333",
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.dpi": 200,
    "savefig.bbox": "tight",
})

ACCENT = "#1f4e8c"      # deep blue
ACCENT_2 = "#c0392b"    # accent red
LIGHT = "#5b8cc4"

# ===========================================================
# 1) BODE PLOT (Frequency Response)
# ===========================================================
# Data from report Section 5: constant 50 mVpp input, Vout measured across RL.
# Av = Vout / Vs (V/V); since Rs = 1 kΩ, transresistance gain Gv/i (kΩ) = Av * 1 kΩ.
freqs_hz = np.array([50, 100, 500, 1_000, 5_000, 10_000, 20_000, 100_000, 200_000, 2_000_000])
av       = np.array([11.6, 19.2, 30.6, 33.0, 34.6, 34.6, 34.6, 34.6, 33.0, 14.6])

# Convert to dB (relative to V/V)
av_db = 20 * np.log10(av)

# Midband reference for -3 dB markers (use the flat plateau ~34.6)
midband = 34.6
midband_db = 20 * np.log10(midband)
minus3_db = midband_db - 3.0
minus3_lin = midband / np.sqrt(2)  # ≈ 24.5

fig, ax1 = plt.subplots(figsize=(8.5, 5))

# Primary axis: gain in dB
ax1.semilogx(freqs_hz, av_db, marker="o", color=ACCENT, linewidth=2,
             markersize=7, markerfacecolor="white", markeredgewidth=1.8,
             label="Measured gain")

# -3 dB reference line
ax1.axhline(minus3_db, color=ACCENT_2, linestyle="--", linewidth=1.2, alpha=0.8,
            label=f"−3 dB from midband ({minus3_db:.1f} dB)")

ax1.set_xlabel("Frequency (Hz)")
ax1.set_ylabel("Gain $A_v = V_{out}/V_s$ (dB)")
ax1.set_title("Measured Frequency Response  —  Transresistance Amplifier\n"
              "Constant 50 mV$_{pp}$ input, output measured across $R_L$ = 10 kΩ",
              pad=14)
ax1.set_xlim(40, 3_000_000)
ax1.set_ylim(15, 35)

# Secondary axis: equivalent transresistance gain in kΩ (since Rs = 1 kΩ)
ax2 = ax1.twinx()
ax2.set_yscale("function", functions=(lambda x: x, lambda x: x))
ax2.set_ylim(ax1.get_ylim())
# convert dB ticks back to kΩ for the right-side label
db_ticks = ax1.get_yticks()
lin_ticks = 10 ** (db_ticks / 20)
ax2.set_yticks(db_ticks)
ax2.set_yticklabels([f"{v:.0f}" for v in lin_ticks])
ax2.set_ylabel("Transresistance gain $G_{v/i}$ (kΩ)", color="#333333")
ax2.grid(False)

# Annotate midband
ax1.annotate("Midband: ≈ 34.6 V/V (≈ 34.6 kΩ)",
             xy=(20_000, 20*np.log10(34.6)), xytext=(800, 33.5),
             fontsize=10, color="#333333",
             arrowprops=dict(arrowstyle="->", color="#666666", lw=0.9))

ax1.legend(loc="lower center", frameon=True, framealpha=0.95)
plt.tight_layout()
plt.savefig("/home/claude/frequency_response.png")
plt.close()
print("Saved frequency_response.png")

# ===========================================================
# 2) GAIN LINEARITY PLOT (Gain vs Input Amplitude at 1 kHz)
# ===========================================================
# Data from report Section 5: 1 kHz, Rs = 1 kΩ
vs_mvpp     = np.array([20, 50, 100, 200])
is_uapp     = np.array([20, 50, 100, 200])
vout_vpp    = np.array([0.700, 1.65, 2.69, 4.30])
gain_kohm   = np.array([35.0, 33.0, 26.9, 21.5])

ideal_gain = 47.0   # |G_Rv/i| = Rf = 47 kΩ
practical_estimate = 27.5  # from small-signal analysis

fig, ax = plt.subplots(figsize=(8.5, 5))

ax.plot(is_uapp, gain_kohm, marker="o", color=ACCENT, linewidth=2,
        markersize=8, markerfacecolor="white", markeredgewidth=1.8,
        label="Measured |gain|")

ax.axhline(ideal_gain, color="#27ae60", linestyle="--", linewidth=1.4,
           label=f"Ideal reference ($R_f$ = {ideal_gain:.0f} kΩ)")
ax.axhline(practical_estimate, color=ACCENT_2, linestyle="--", linewidth=1.4,
           label=f"Small-signal estimate ({practical_estimate:.1f} kΩ)")

# annotate each point with Vout
for x, y, v in zip(is_uapp, gain_kohm, vout_vpp):
    ax.annotate(f"$V_{{out}}$ = {v:.2f} $V_{{pp}}$",
                xy=(x, y), xytext=(8, 8), textcoords="offset points",
                fontsize=9, color="#444444")

ax.set_xlabel("Input current amplitude $i_s$ (μA$_{pp}$)")
ax.set_ylabel("Measured transresistance |gain| (kΩ)")
ax.set_title("Gain vs Input Amplitude at 1 kHz  —  Small-Signal Linearity\n"
             "Larger inputs push the amplifier out of the small-signal region",
             pad=14)
ax.set_xlim(0, 220)
ax.set_ylim(15, 50)
ax.legend(loc="upper right", frameon=True, framealpha=0.95)

plt.tight_layout()
plt.savefig("/home/claude/gain_linearity.png")
plt.close()
print("Saved gain_linearity.png")

# ===========================================================
# Estimate -3 dB bandwidth by linear interpolation in log-freq / dB space
# ===========================================================
def interp_minus3(freqs, gains_db, target_db, side="low"):
    """Find the frequency where gain crosses target_db, interpolating in log-f."""
    log_f = np.log10(freqs)
    if side == "low":
        # walk from low to high until we cross above target
        for i in range(len(gains_db) - 1):
            if gains_db[i] < target_db <= gains_db[i+1]:
                # interpolate
                f_lo, f_hi = log_f[i], log_f[i+1]
                g_lo, g_hi = gains_db[i], gains_db[i+1]
                frac = (target_db - g_lo) / (g_hi - g_lo)
                return 10 ** (f_lo + frac * (f_hi - f_lo))
    else:  # high side
        for i in range(len(gains_db) - 1, 0, -1):
            if gains_db[i] < target_db <= gains_db[i-1]:
                f_hi, f_lo = log_f[i], log_f[i-1]
                g_hi, g_lo = gains_db[i], gains_db[i-1]
                frac = (target_db - g_hi) / (g_lo - g_hi)
                return 10 ** (f_hi + frac * (f_lo - f_hi))
    return None

f_low  = interp_minus3(freqs_hz, av_db, minus3_db, side="low")
f_high = interp_minus3(freqs_hz, av_db, minus3_db, side="high")
print(f"Approx -3 dB low corner:  {f_low:.1f} Hz")
print(f"Approx -3 dB high corner: {f_high:.1f} Hz")
print(f"Approx -3 dB bandwidth:   {f_high - f_low:.1f} Hz "
      f"(~{(f_high - f_low)/1000:.0f} kHz)")
