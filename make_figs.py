import numpy as np, pandas as pd, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from compat import compatibility_matrix
from matcher import optimal_matching

NAVY="#1F3A5F"; TEAL="#2A9D8F"; ORANGE="#E76F51"; GREY="#EEF1F5"

# ---------- 1. flow diagram ----------
fig, ax = plt.subplots(figsize=(10, 3.6)); ax.axis("off"); ax.set_xlim(0, 102); ax.set_ylim(0, 36)
steps = [("1. Questionnaire\n(HTML form)", NAVY), ("2. Flask API\nvalidate + save", NAVY), ("3. SQLite\nstudents table", NAVY),
         ("4. Normalise\n0..1 features", TEAL), ("5. Compatibility\nn x n matrix", TEAL), ("6. Blossom\nmax-weight\nmatching", ORANGE),
         ("7. Rooms saved\n+ shown to\nwarden", NAVY)]
w, gap = 12.0, 2.3
for i, (t, c) in enumerate(steps):
    x = 1 + i*(w+gap)
    ax.add_patch(FancyBboxPatch((x, 12), w, 12, boxstyle="round,pad=0.3", fc=c, ec="none"))
    ax.text(x+w/2, 18, t, ha="center", va="center", color="white", fontsize=6.8, fontweight="bold")
    if i < len(steps)-1: ax.annotate("", xy=(x+w+gap-0.2, 18), xytext=(x+w+0.3, 18), arrowprops=dict(arrowstyle="->", lw=1.6, color="#444"))
ax.text(50, 31, "RoomSync end-to-end flow", ha="center", fontsize=13, fontweight="bold", color=NAVY)
ax.text(50, 5, "Blue = web/data layer     Green = feature + scoring layer     Orange = optimisation layer", ha="center", fontsize=8.5, color="#444")
plt.savefig("out/fig_flow.png", dpi=200, bbox_inches="tight"); plt.close()

# ---------- 2. heatmap (female block, sorted by archetype) ----------
df = pd.read_csv("data/students.csv"); F = df[df.gender=="F"].reset_index(drop=True)
F = F.sort_values(["archetype_hidden","student_id"]).reset_index(drop=True)
S = compatibility_matrix(F)
fig, ax = plt.subplots(figsize=(6.2, 5.4))
im = ax.imshow(S, cmap="YlGnBu", vmin=0, vmax=1)
bounds = F.archetype_hidden.ne(F.archetype_hidden.shift()).to_numpy().nonzero()[0]
for b in bounds[1:]: ax.axhline(b-0.5, color="red", lw=1); ax.axvline(b-0.5, color="red", lw=1)
ax.set_xticks(range(len(F))); ax.set_yticks(range(len(F)))
ax.set_xticklabels(F.student_id, rotation=90, fontsize=6); ax.set_yticklabels(F.student_id, fontsize=6)
ax.set_title("Compatibility matrix (20 students, sorted by hidden type)\nRed lines separate early-birds / balanced / night-owls", fontsize=9)
plt.colorbar(im, fraction=0.046, pad=0.03); plt.savefig("out/fig_heatmap.png", dpi=200, bbox_inches="tight"); plt.close()

# ---------- 3. strategy comparison ----------
R = pd.DataFrame(json.load(open("out/results.json"))).T
fig, ax = plt.subplots(figsize=(6.6, 3.6)); x = np.arange(2); wd = 0.2
for k,(col,c) in enumerate([("random","#B0B7C3"),("first_come","#7D8CA3"),("greedy",TEAL),("optimal",ORANGE)]):
    bars = ax.bar(x+(k-1.5)*wd, R[col], wd, label=col.replace("_"," "), color=c)
    for b in bars: ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.01, f"{b.get_height():.2f}", ha="center", fontsize=7)
ax.set_xticks(x); ax.set_xticklabels(["Girls block","Boys block"]); ax.set_ylim(0,1.0)
ax.set_ylabel("Average compatibility per room"); ax.legend(fontsize=8, ncol=4, loc="upper center", frameon=False)
ax.set_title("Allocation strategies compared", fontsize=10); plt.savefig("out/fig_compare.png", dpi=200, bbox_inches="tight"); plt.close()
print("figures done")
