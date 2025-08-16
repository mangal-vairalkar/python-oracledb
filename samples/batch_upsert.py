#!/usr/bin/env python3
"""
batch_upsert.py — Demonstrates Oracle MERGE (UPSERT) with array binding
Requires: python-oracledb (thin or thick), an accessible Oracle schema.

Usage:
  python batch_upsert.py "user/password@host:port/service"
"""

from __future__ import annotations
import sys
import oracledb

DDL = """
CREATE TABLE upsert_demo (
    id        NUMBER PRIMARY KEY,
    name      VARCHAR2(100),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
"""

MERGE_SQL = """
MERGE INTO upsert_demo d
USING (
  SELECT :id   AS id,
         :name AS name
  FROM dual
) s
ON (d.id = s.id)
WHEN MATCHED THEN
  UPDATE SET d.name = s.name, d.updated_at = SYSTIMESTAMP
WHEN NOT MATCHED THEN
  INSERT (id, name) VALUES (s.id, s.name)
"""

def ensure_table(conn):
    cur = conn.cursor()
    try:
        cur.execute(DDL)
        print("Created table UPSERT_DEMO")
    except oracledb.DatabaseError as e:
        # ORA-00955: name is already used by an existing object
        if "ORA-00955" in str(e):
            pass
        else:
            raise

def main():
    if len(sys.argv) != 2:
        print("Usage: python batch_upsert.py 'user/password@host:port/service'")
        sys.exit(2)

    dsn = sys.argv[1]
    with oracledb.connect(dsn) as conn:
        ensure_table(conn)
        rows = [(1, "Alpha"), (2, "Beta"), (3, "Gamma")]
        cur = conn.cursor()

        # Optional but helps performance and stability with array binding
        cur.setinputsizes(id=int, name=oracledb.DB_TYPE_VARCHAR)
        cur.executemany(MERGE_SQL, [{"id": r[0], "name": r[1]} for r in rows], batcherrors=True)

        # Show results
        cur.execute("SELECT id, name, TO_CHAR(updated_at,'YYYY-MM-DD HH24:MI:SS') FROM upsert_demo ORDER BY id")
        for r in cur:
            print(r)

if __name__ == "__main__":
    main()
