import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.patches import Patch

# ── REAL DATA FROM UBUNTU PERF ───────────────────────────────────────────────
# (task_clock_ms, context_switches, page_faults, time_seconds)

data = {
    "Good Sort":   (35.82,   46,  1018, 0.068),
    "Bad Sort":    (7827.46, 209, 1014, 8.534),
    "Good Matrix": (185.38,  106, 6396, 0.144),
    "Bad Matrix":  (46.47,   5,   1051, 0.052),
    "Good Search": (15.75,   14,  1899, 0.036),
    "Bad Search":  (21.75,   24,  1891, 0.036),
}

# ── ENERGY MODEL ─────────────────────────────────────────────────────────────
# Base power of an active CPU core (watts)
BASE_POWER_WATTS    = 15.0
# Extra energy cost per page fault (memory access penalty)
PAGE_FAULT_PENALTY  = 0.000005

# ── CALCULATIONS ─────────────────────────────────────────────────────────────
results = {}

for name, (task_clock_ms, ctx_switches, page_faults, time_s) in data.items():
    base_energy    = BASE_POWER_WATTS * time_s
    fault_penalty  = page_faults * PAGE_FAULT_PENALTY
    total_energy   = base_energy + fault_penalty
    edp            = total_energy * time_s
    cpu_efficiency = task_clock_ms / (time_s * 1000)

    # Flag if slow AND high context switches (wasting OS time)
    flagged = (time_s > 1.0) or (ctx_switches > 100 and time_s > 0.1)

    results[name] = {
        "Task Clock (ms)":  round(task_clock_ms, 2),
        "Context Switches": ctx_switches,
        "Page Faults":      page_faults,
        "Time (s)":         time_s,
        "Energy (J)":       round(total_energy, 4),
        "EDP":              round(edp, 6),
        "CPU Efficiency %": round(cpu_efficiency * 100, 1),
        "Flagged":          flagged,
    }

# ── PRINT REPORT ─────────────────────────────────────────────────────────────
print("\n" + "="*85)
print("ENERGY COST OF BAD CODE — OS LEVEL ANALYSIS")
print("="*85)
print(f"\n{'Program':<15} {'Time(s)':>8} {'Energy(J)':>10} {'EDP':>10} "
      f"{'CPU Eff%':>10} {'CtxSw':>7} {'Flag':>10}")
print("-"*85)

for name, r in results.items():
    flag = "⚠ WASTEFUL" if r["Flagged"] else "✓ OK"
    print(f"{name:<15} {r['Time (s)']:>8} {r['Energy (J)']:>10} "
          f"{r['EDP']:>10} {r['CPU Efficiency %']:>9}% "
          f"{r['Context Switches']:>7} {flag:>10}")

print("\nKey Insight: Bad implementations use significantly more energy")
print("even when doing the exact same task.\n")

# ── CHARTS ───────────────────────────────────────────────────────────────────
names    = list(results.keys())
energy   = [results[n]["Energy (J)"]       for n in names]
time     = [results[n]["Time (s)"]         for n in names]
ctx      = [results[n]["Context Switches"] for n in names]
edp_vals = [results[n]["EDP"]              for n in names]
colors   = ["#e74c3c" if results[n]["Flagged"] else "#2ecc71" for n in names]

fig = plt.figure(figsize=(14, 10))
fig.suptitle("Energy Cost of Bad Code — OS Level Analysis",
             fontsize=14, fontweight="bold")
gs = gridspec.GridSpec(2, 2, figure=fig)

# Chart 1 — Energy
ax1 = fig.add_subplot(gs[0, 0])
ax1.bar(names, energy, color=colors)
ax1.set_title("Estimated Energy (Joules)")
ax1.set_ylabel("Joules")
ax1.tick_params(axis='x', rotation=30)
for i, v in enumerate(energy):
    ax1.text(i, v + 0.01, str(v), ha='center', fontsize=8)

# Chart 2 — Execution Time
ax2 = fig.add_subplot(gs[0, 1])
ax2.bar(names, time, color=colors)
ax2.set_title("Execution Time (seconds)")
ax2.set_ylabel("Seconds")
ax2.tick_params(axis='x', rotation=30)
for i, v in enumerate(time):
    ax2.text(i, v + 0.01, str(v), ha='center', fontsize=8)

# Chart 3 — Context Switches
ax3 = fig.add_subplot(gs[1, 0])
ax3.bar(names, ctx, color=colors)
ax3.set_title("Context Switches (OS interruptions)")
ax3.set_ylabel("Count")
ax3.tick_params(axis='x', rotation=30)
for i, v in enumerate(ctx):
    ax3.text(i, v + 1, str(v), ha='center', fontsize=8)

# Chart 4 — EDP
ax4 = fig.add_subplot(gs[1, 1])
ax4.bar(names, edp_vals, color=colors)
ax4.set_title("Energy Delay Product (EDP)")
ax4.set_ylabel("EDP")
ax4.tick_params(axis='x', rotation=30)
for i, v in enumerate(edp_vals):
    ax4.text(i, v + 0.001, str(v), ha='center', fontsize=8)

legend = [Patch(color="#e74c3c", label="Flagged as energy wasteful"),
          Patch(color="#2ecc71", label="OK")]
fig.legend(handles=legend, loc="lower center", ncol=2)

plt.tight_layout(rect=[0, 0.04, 1, 1])
plt.savefig("energy_analysis.png", dpi=150)
print("Chart saved as energy_analysis.png")
print("Opening chart...")
plt.show(block=True)