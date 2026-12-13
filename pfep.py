"""Independent, fictional assembly-line example. Run with Python 3.9+."""
import csv
import html
import sqlite3
from pathlib import Path

# Assembly, component, operation. Repeat demand is intentional.
BOM = [
    ("Bike", "Grip", "10"), ("Bike", "Bolt", "10"),
    ("Bike", "Bolt", "20"), ("Bike", "Seat", "20"),
    ("Bike", "Light", "30"), ("Bike", "Bell", "40"),
    ("Bike", "Cable", "10"), ("Bike", "Cable", "20"),
    ("Bike", "Bolt", "10"),
]
ROUTES = [("Bike", "10", "Steering"), ("Bike", "20", "Frame"),
          ("Bike", "30", "Electrical")]
# Component, station, delivery method, destination
PLANS = [
    ("Grip", "Steering", "Kit", "S01"),
    ("Bolt", "Steering", "Kanban", "S02"),
    ("Seat", "Frame", "Kit", "F01"),
    ("Light", "Electrical", "Kit", ""),
    ("Cable", "Steering", "Kanban", "S03"),
    ("Cable", "Frame", "Kit", "F02"),
]

QUERY = """
WITH demand AS (
 SELECT DISTINCT b.part, r.station,
        CASE WHEN r.station IS NULL THEN b.assembly || '/' || b.op ELSE '' END AS missing_route
 FROM bom b LEFT JOIN route r USING (assembly, op)
)
SELECT d.part, coalesce(d.station,''), d.missing_route,
       coalesce(p.method,''), coalesce(p.bin,''),
       CASE WHEN d.station IS NULL THEN 'Map operation'
            WHEN p.part IS NULL THEN 'Create plan'
            WHEN trim(coalesce(p.method,'')) = '' THEN 'Assign method'
            WHEN trim(coalesce(p.bin,'')) = '' THEN 'Assign bin'
            ELSE 'Ready' END
FROM demand d LEFT JOIN plan p USING (part,station)
ORDER BY 6,1,2,3
"""


def analyze(bom=BOM, routes=ROUTES, plans=PLANS):
    db = sqlite3.connect(':memory:')
    try:
        db.executescript("""
        CREATE TABLE bom(assembly TEXT, part TEXT, op TEXT);
        CREATE TABLE route(assembly TEXT, op TEXT, station TEXT NOT NULL
            CHECK(trim(station) <> ''), PRIMARY KEY(assembly,op));
        CREATE TABLE plan(part TEXT, station TEXT, method TEXT, bin TEXT,
            PRIMARY KEY(part,station));
        """)
        for table, rows, fields in [('bom', bom, 3), ('route', routes, 3), ('plan', plans, 4)]:
            slots = ','.join(['?'] * fields)
            db.executemany(f'INSERT INTO {table} VALUES ({slots})', rows)
        return db.execute(QUERY).fetchall()
    finally:
        db.close()


def metrics(rows):
    known = [row for row in rows if row[1]]
    return sum(row[-1] == 'Ready' for row in known), len(known), len(rows)-len(known)


def report(rows, folder):
    folder.mkdir(parents=True, exist_ok=True)
    headers = ['Part', 'Station', 'Unmapped operation', 'Method', 'Bin', 'Action']
    with (folder / 'review.csv').open('w', newline='', encoding='utf-8') as stream:
        writer = csv.writer(stream)
        writer.writerow(headers)
        writer.writerows(rows)
    ready, total, unknown = metrics(rows)
    rate = f'{ready/total:.1%}' if total else 'N/A'
    head = ''.join(f'<th>{name}</th>' for name in headers)
    body = ''
    for row in rows:
        cells = ''.join(f'<td>{html.escape(value or "—")}</td>' for value in row)
        status = 'ok' if row[-1] == 'Ready' else 'review'
        body += f'<tr class="{status}">{cells}</tr>'
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Line readiness | Bicycle assembly</title>
<style>
body{{margin:5% auto;padding:0 4%;max-width:940px;background:#f6f5f0;color:#183444;font:16px system-ui}}
header{{background:#142f40;color:white;padding:28px;border-top:5px solid #d7a358}}
small{{letter-spacing:2px;color:#f4c780}}h1{{font:36px Georgia;margin:16px 0}}
section{{overflow:auto}}table{{border-collapse:collapse;width:100%;background:white}}
td,th{{padding:14px;text-align:left;border-bottom:1px solid #dee4e6}}
th{{background:#e6ecee}}td:last-child{{font-weight:bold;color:#933e13}}
.ok td:last-child{{color:#136554}}button{{padding:10px 16px;margin:20px 0;cursor:pointer}}
.hide .ok{{display:none}}</style>
<header><small>BICYCLE ASSEMBLY / SYNTHETIC DATA</small>
<h1>{rate} delivery readiness</h1>
{ready} of {total} mapped pairs ready · {total-ready} delivery gaps · {unknown} unmapped records</header>
<button onclick="this.textContent=document.body.classList.toggle('hide')?'Show all rows':'Show exceptions only'">Show exceptions only</button>
<section><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></section>
<p>Unmapped operations are excluded from the readiness percentage.</p></html>"""
    (folder / 'index.html').write_text(page, encoding='utf-8')
    print(f'{ready}/{total} ready ({rate}), {unknown} unmapped. Open {folder / "index.html"}')


if __name__ == '__main__':
    report(analyze(), Path('output'))
