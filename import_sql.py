"""
Simple SQL dump importer that understands DELIMITER statements enough to run MySQL dumps
using mysql-connector-python.

Usage example:
  .\.venv\Scripts\python.exe import_sql.py --host localhost --user root --password secret --database recipe_manager --file "C:\path\to\dump.sql"

This script executes each statement and prints progress. It skips empty statements and continues on errors.
"""
import argparse
import mysql.connector
import sys


def run_import(cfg, sqlfile_path):
    conn = mysql.connector.connect(host=cfg['host'], user=cfg['user'], password=cfg['password'], database=cfg['database'], port=cfg.get('port', 3306))
    cur = conn.cursor()
    print(f"Connected to {cfg['host']}:{cfg.get('port', 3306)}, DB={cfg['database']}")
    delim = ';'
    stmt_lines = []
    executed = 0
    with open(sqlfile_path, 'r', encoding='utf-8', errors='ignore') as f:
        for raw in f:
            line = raw.rstrip('\n')
            if line.strip().startswith('DELIMITER'):
                # change delimiter
                parts = line.split()
                if len(parts) >= 2:
                    delim = parts[1]
                else:
                    delim = ';'
                continue
            # skip comment-only lines
            if line.strip().startswith('--') or line.strip().startswith('/*') and line.strip().endswith('*/'):
                continue
            stmt_lines.append(line)
            joined = '\n'.join(stmt_lines).strip()
            if joined.endswith(delim):
                # remove trailing delimiter
                stmt = joined[: -len(delim)].strip()
                stmt_lines = []
                if not stmt:
                    continue
                try:
                    # mysql-connector doesn't accept multiple statements in execute by default; we send single statements
                    cur.execute(stmt)
                    # try fetching results to clear any results
                    try:
                        _ = cur.fetchall()
                    except Exception:
                        pass
                    executed += 1
                    if executed % 50 == 0:
                        print(f"Executed {executed} statements...")
                except mysql.connector.Error as err:
                    print(f"ERROR executing statement (# {executed+1}): {err}")
                    print('--- statement start ---')
                    print(stmt[:1000])
                    print('--- statement end ---')
                    # continue on error
        # end for
    conn.commit()
    cur.close()
    conn.close()
    print(f"Import finished. Executed approx {executed} statements.")


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--host', default='localhost')
    p.add_argument('--port', type=int, default=3306)
    p.add_argument('--user', default='root')
    p.add_argument('--password', default='')
    p.add_argument('--database', default='recipe_manager')
    p.add_argument('--file', required=True)
    args = p.parse_args()
    cfg = dict(host=args.host, port=args.port, user=args.user, password=args.password, database=args.database)
    try:
        run_import(cfg, args.file)
    except Exception as e:
        print('Import failed:', e)
        sys.exit(2)
