"""Run with Python 3 and openpyxl installed."""
from pathlib import Path
import csv
import json
import sqlite3
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill

root = Path(__file__).resolve().parent
counts = json.loads((root / 'counts.json').read_text())
book = Workbook()
book.remove(book.active)
db = sqlite3.connect(root / 'outputs' / 'analysis.sqlite')
with db:
    for name, count in counts.items():
        path = root / name
        with path.open(encoding='utf8', newline='') as stream:
            header, *rows = csv.reader(stream)
        assert len(rows) == count
        table = '"' + path.stem.replace('"', '""') + '"'
        columns = ','.join('"' + col + '" TEXT' for col in header)
        marks = ','.join('?' for col in header)
        db.execute(f'DROP TABLE IF EXISTS {table}')
        db.execute(f'CREATE TABLE {table} ({columns})')
        db.executemany(f'INSERT INTO {table} VALUES ({marks})', rows)
        if name.startswith('outputs/'):
            ws = book.create_sheet(path.stem)
            ws.append(header)
            for cell in ws[1]:
                cell.font = Font(bold=True, color='FFFFFF')
                cell.fill = PatternFill('solid', fgColor='163549')
                ws.column_dimensions[cell.column_letter].width = 19
            for row in rows:
                ws.append(row)
            ws.freeze_panes = 'B2'
            ws.auto_filter.ref = ws.dimensions
db.close()
dest = root / 'outputs' / 'PFEP.xlsx'
book.save(dest)
check = load_workbook(dest, read_only=True)
assert len(check.sheetnames) == 10
for ws in check:
    assert ws.max_row-1 == counts['outputs/'+ws.title+'.csv']
check.close()
print('Verified ten worksheet counts:', dest)
