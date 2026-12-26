"""Draw the Canada breadth chart from a ca_breadth_data.json file.
Usage: python3 tools/ca_breadth.py <date>/ca_breadth_data.json <date>/ca_breadth_<date>.png
JSON: {"date": "YYYY-MM-DD", "week_label": "Dec 24, 2026", "header": "TSX stocks: ...",
       "sources": "TSX Daily Trading Reports, WalletInvestor", "breadth_source": "Barchart (Dec 24 close)" or null,
       "rows": [{"sector": "Tech", "phase": "Market bottom", "m1_vs_tsx": 19.2, "above_200d": 60, "above_50d": 53}, ...]}
above_200d / above_50d may be null (shown as n/a, verdict "No data")."""
import json, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
for f in fm.findSystemFonts():
    if 'Inter' in f: fm.fontManager.addfont(f)
if any('Inter' in f.name for f in fm.fontManager.ttflist): plt.rcParams['font.family'] = 'Inter'
d = json.load(open(sys.argv[1])); out = sys.argv[2]
pc = {"Market bottom": "#2563eb", "Bull market": "#16a34a", "Market top": "#d97706", "Bear market": "#dc2626"}
def verdict(r, a):
    if a is None or r is None: return ("No data", "#9ca3af")
    if r > 0: return ("Confirmed", "#15803d") if a >= 50 else ("Narrow", "#c2410c")
    return ("Broadening", "#1d4ed8") if a >= 50 else ("Weak", "#b91c1c")
fig = plt.figure(figsize=(12, 8.6), dpi=100); ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
ax.set_xlim(0, 1200); ax.set_ylim(860, 0)
ax.text(36, 52, "Breadth check", fontsize=28, weight='bold', va='center')
ax.text(36, 96, d["header"], fontsize=16, color='#6b7280', va='center')
for x, ha, t in [(36,'left','Sector'),(273,'left','Phase'),(566,'right','1 mo vs TSX'),(757,'right','Above 200d'),(926,'right','Above 50d'),(973,'left','Verdict')]:
    ax.text(x, 130, t, fontsize=17, color='#6b7280', weight='semibold', ha=ha, va='center')
y = 183; missing = False
for row in d["rows"]:
    r, a2, a5 = row.get("m1_vs_tsx"), row.get("above_200d"), row.get("above_50d")
    ax.text(36, y, row["sector"], fontsize=18, weight='bold', va='center')
    ax.text(273, y, row["phase"], fontsize=18, color=pc.get(row["phase"], '#111'), va='center')
    ax.text(566, y, "n/a" if r is None else f"{r:+.1f}".replace('-', '−'), fontsize=18, weight='bold',
            color='#9ca3af' if r is None else ('#15803d' if r > 0 else '#b91c1c'), ha='right', va='center')
    for x, v in ((757, a2), (926, a5)):
        if v is None: missing = True
        ax.text(x, y, "n/a" if v is None else f"{v:.0f}%", fontsize=18,
                color='#9ca3af' if v is None else ('#15803d' if v >= 50 else '#b91c1c'), ha='right', va='center')
    t, c = verdict(r, a5); ax.text(973, y, t, fontsize=18, weight='bold', color=c, va='center')
    ax.plot([36, 1164], [y + 27, y + 27], color='#e5e7eb', lw=1); y += 53
if missing:
    ax.text(36, 791, "Sector breadth was not available this week, so some verdicts are missing.", fontsize=13, color='#6b7280', va='center')
else:
    ax.text(36, 780, "Sector columns: % of each TSX sector's large caps above the average (Barchart). Beat TSX + half above 50-day = Confirmed;", fontsize=12.5, color='#6b7280', va='center')
    ax.text(36, 802, "fewer = Narrow. Trailing + half above = Broadening; fewer = Weak.", fontsize=12.5, color='#6b7280', va='center')
src = d["sources"] + (", " + d["breadth_source"] if d.get("breadth_source") else "")
ax.text(36, 838, f"Data: {src} · week ending {d['week_label']} · Not financial advice", fontsize=12, color='#6b7280', va='center')
fig.savefig(out, dpi=100, facecolor='white')
print("wrote", out, "missing" if missing else "complete")
