"""Print the published-vs-generated HTML table of the README from compare.csv, not_reproduced.csv and
table2.csv.  Run: python readme_tables.py"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS = ["alpha_t,t", "alpha_t,t-1", "alpha_t,t-2", "alpha_t,0"]
HEAD = {"alpha_t,t": "α<sub>t,t</sub>", "alpha_t,t-1": "α<sub>t,t-1</sub>", "alpha_t,t-2": "α<sub>t,t-2</sub>", "alpha_t,0": "α<sub>t,0</sub>"}
cmp_ = {(r["coefficient"], int(r["hour"])): r for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
nr = {(r["coefficient"], int(r["hour"])): r for r in csv.DictReader(open(HERE / "not_reproduced.csv", encoding="utf-8"))}
tab = {r[0]: r[1:] for r in list(csv.reader(open(HERE / "table2.csv", encoding="utf-8")))[1:]}
SWAP = {("alpha_t,0", 17), ("alpha_t,0", 18)}
out = ['<table>', '  <thead>', '    <tr><th rowspan="2">Time (hour)</th>'
       + "".join(f'<th colspan="2">{HEAD[r]}</th>' for r in ROWS) + '</tr>',
       '    <tr>' + "<th>published</th><th>generated</th>" * 4 + '</tr>', '  </thead>', '  <tbody>']
for h in range(1, 25):
    cells = []
    for r in ROWS:
        pub = tab[r][h - 1]
        if (r, h) in cmp_:
            g = f"{float(cmp_[(r, h)]['generated']):.2f}" + ("†" if (r, h) in SWAP else "")
        elif nr[(r, h)]["generated_at_slot"]:
            g = f"{float(nr[(r, h)]['generated_at_slot']):.2f}‡"
        else:
            g = "—"
        cells.append(f'<td align="right">{pub}</td><td align="right">{g}</td>')
    out.append(f'    <tr><td align="center">{h}</td>' + "".join(cells) + '</tr>')
out += ['  </tbody>', '</table>']
print("\n".join(out))
