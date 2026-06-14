#!/usr/bin/env python
"""Housing keyword filter for ARC grant result sets.

`search.py` can only filter the ARC API at the 4-digit Field of Research group
level, so the closest housing pull is the union of groups 3304 (Urban and
Regional Planning) and 4407 (Policy and Administration). Group 4407 in particular
covers all policy research, not just the 6-digit field 440707 Housing policy, so
the raw group results contain a lot of non-housing grants.

This script post-filters such a result set down to grants whose summary or
national interest statement actually mention housing, using the keyword list
below (word-boundary matched, case-insensitive). It adds a `matched_keywords`
column so every match is auditable.

Usage:
    python housing_filter.py results/<input>.db --out results/housing_filtered
"""
import argparse
import csv
import json
import re
import sqlite3

# Housing-specific terms. Kept deliberately tight: broad words like "residential"
# or "affordable" on their own produced false positives (transport, aged care),
# so they are excluded. "rental" is retained as a core housing term even though it
# occasionally matches incidentally (e.g. "rental expenses") — check
# matched_keywords when a grant matches on a single term.
KEYWORDS = [
    r"housing", r"homeless\w*", r"renter\w*", r"renting", r"rental",
    r"tenant\w*", r"tenanc\w*", r"evict\w*", r"mortgage\w*", r"landlord\w*",
    r"dwelling\w*", r"home ?owner\w*", r"home ?ownership",
    r"social housing", r"public housing", r"affordable housing", r"real estate",
]
PATTERN = re.compile(r"\b(" + "|".join(KEYWORDS) + r")\b", re.IGNORECASE)

# Fields scanned for keyword matches.
TEXT_FIELDS = ["grant_summary", "national_interest_test_statement"]


def matched_keywords(row):
    blob = " ".join(str(row[f] or "") for f in TEXT_FIELDS if f in row.keys())
    return sorted({m.group(0).lower() for m in PATTERN.finditer(blob)})


def main():
    ap = argparse.ArgumentParser(description="Filter an ARC results DB to housing grants")
    ap.add_argument("db", help="Input SQLite results database (table 'grants')")
    ap.add_argument("--out", default="results/housing_filtered",
                    help="Output basename (writes <out>.csv and <out>.db)")
    args = ap.parse_args()

    con = sqlite3.connect(args.db)
    con.row_factory = sqlite3.Row
    rows = list(con.execute("SELECT * FROM grants"))
    cols = [d[0] for d in con.execute("SELECT * FROM grants").description]
    con.close()

    out_cols = cols + ["matched_keywords"]
    kept = []
    for r in rows:
        kws = matched_keywords(r)
        if kws:
            d = {c: r[c] for c in cols}
            d["matched_keywords"] = "; ".join(kws)
            kept.append(d)
    kept.sort(key=lambda d: (d.get("announced_funding_amount") or 0), reverse=True)

    csv_path = f"{args.out}.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=out_cols)
        w.writeheader()
        w.writerows(kept)

    db_path = f"{args.out}.db"
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS grants")
    defs = []
    for c in out_cols:
        t = "REAL" if c in ("announced_funding_amount", "current_funding_amount") else "TEXT"
        defs.append(f"`{c}` {t}" + (" PRIMARY KEY" if c == "id" else ""))
    cur.execute(f"CREATE TABLE grants ({', '.join(defs)})")
    ph = ", ".join(["?"] * len(out_cols))
    for d in kept:
        cur.execute(
            f"INSERT INTO grants ({', '.join('`' + c + '`' for c in out_cols)}) VALUES ({ph})",
            [d.get(c) for c in out_cols],
        )
    con.commit()
    con.close()

    total = sum(d.get("announced_funding_amount") or 0 for d in kept)
    print(f"Matched {len(kept)} / {len(rows)} grants (${total:,.0f})")
    print(f"Wrote {csv_path} and {db_path}")


if __name__ == "__main__":
    main()
