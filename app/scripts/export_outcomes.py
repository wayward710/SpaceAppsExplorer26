import argparse
import sqlite3
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument('--db', required=True, type=Path)
p.add_argument('--out', required=True, type=Path)
a = p.parse_args()
def q(v):
    return 'NULL' if v is None else "'" + str(v).replace("'", "''") + "'"
with sqlite3.connect(a.db.resolve().as_uri() + '?mode=ro', uri=True) as c:
    rows = c.execute('SELECT p.id,o.stage,o.award_name,o.announced_at,o.observed_at,o.source_url FROM competition_outcomes o JOIN projects p ON p.team_id=o.team_id ORDER BY p.id,o.stage').fetchall()
    if len(rows) != c.execute('SELECT COUNT(*) FROM competition_outcomes').fetchone()[0]:
        raise RuntimeError('Unmatched outcomes')
a.out.parent.mkdir(parents=True, exist_ok=True)
with a.out.open('w', encoding='utf-8') as f:
    for row in rows:
        f.write('INSERT INTO project_outcomes(project_id,stage,award_name,announced_at,observed_at,source_url) VALUES (' + ','.join(map(q,row)) + ') ON CONFLICT(project_id,stage) DO UPDATE SET award_name=excluded.award_name,announced_at=excluded.announced_at,observed_at=excluded.observed_at,source_url=excluded.source_url;\n')
print(f'Exported {len(rows)} outcomes to {a.out}')
