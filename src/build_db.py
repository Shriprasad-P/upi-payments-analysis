"""Load the PhonePe Pulse JSON files into a SQLite star schema.

Usage: python src/build_db.py --pulse ./pulse --db pulse.db
"""
import argparse
import json
import sqlite3
from pathlib import Path

SCHEMA = """
DROP TABLE IF EXISTS fact_category;
DROP TABLE IF EXISTS fact_state_quarter;
DROP TABLE IF EXISTS fact_district_quarter;
DROP TABLE IF EXISTS dim_district;
DROP TABLE IF EXISTS dim_state;
DROP TABLE IF EXISTS dim_quarter;

CREATE TABLE dim_quarter (
    quarter_id  INTEGER PRIMARY KEY,   -- 20263 = 2026 Q3
    year        INTEGER NOT NULL,
    quarter     INTEGER NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    label       TEXT    NOT NULL
);
CREATE TABLE dim_state (
    state_id    INTEGER PRIMARY KEY,
    state       TEXT NOT NULL UNIQUE
);
CREATE TABLE dim_district (
    district_id INTEGER PRIMARY KEY,
    state_id    INTEGER NOT NULL REFERENCES dim_state,
    district    TEXT NOT NULL,
    UNIQUE (state_id, district)
);
CREATE TABLE fact_state_quarter (
    quarter_id  INTEGER NOT NULL REFERENCES dim_quarter,
    state_id    INTEGER NOT NULL REFERENCES dim_state,
    txn_count   INTEGER NOT NULL,      -- payments made in the quarter
    txn_amount  REAL    NOT NULL,      -- rupees moved in the quarter
    users       INTEGER,               -- registered users to date
    merchants   INTEGER,               -- registered merchants to date
    PRIMARY KEY (quarter_id, state_id)
);
CREATE TABLE fact_category (
    quarter_id  INTEGER NOT NULL REFERENCES dim_quarter,
    state_id    INTEGER NOT NULL REFERENCES dim_state,
    category    TEXT    NOT NULL,      -- P2P, Retail, Utility
    txn_count   INTEGER NOT NULL,
    PRIMARY KEY (quarter_id, state_id, category)
);
CREATE TABLE fact_district_quarter (
    quarter_id  INTEGER NOT NULL REFERENCES dim_quarter,
    district_id INTEGER NOT NULL REFERENCES dim_district,
    txn_count   INTEGER NOT NULL,
    txn_amount  REAL    NOT NULL,
    users       INTEGER,
    merchants   INTEGER,
    PRIMARY KEY (quarter_id, district_id)
);
"""


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))["data"]


def key(name):
    """'dadra-&-nagar-haveli' and 'dadra & nagar haveli' are the same state."""
    return " ".join(name.replace("-", " ").split()).lower()


def transactions(path):
    return {key(r["name"]): (r["metric"][0]["count"], r["metric"][0]["amount"])
            for r in read(path)["hoverDataList"]}


def registered(path):
    if not path.exists():
        return {}
    data = read(path).get("hoverData") or {}
    return {key(k): v["registeredCount"] for k, v in data.items()}


def quarters(folder):
    for path in sorted(folder.glob("[0-9]*/[1-4].json")):
        yield int(path.parent.name), int(path.stem)


def build(pulse, db_path):
    root = Path(pulse) / "data"
    hover = "{}/hover/country/india"
    con = sqlite3.connect(db_path)
    con.executescript(SCHEMA)

    states = {}
    for i, name in enumerate(sorted(transactions(
            root / "map" / hover.format("transaction") / "2026" / "3.json")), 1):
        states[name] = i
        con.execute("INSERT INTO dim_state VALUES (?, ?)", (i, name.title()))

    folders = {key(p.name): p.name for p in
               (root / "map" / hover.format("transaction") / "state").iterdir()}
    assert set(folders) == set(states), set(folders) ^ set(states)

    districts = {}
    for year, q in quarters(root / "map" / hover.format("transaction")):
        qid = year * 10 + q
        con.execute("INSERT INTO dim_quarter VALUES (?,?,?,?)", (qid, year, q, f"{year} Q{q}"))
        rel = f"{year}/{q}.json"
        txn, usr, mer = (root / "map" / hover.format(m) / rel
                         for m in ("transaction", "user", "merchant"))
        users, merchants = registered(usr), registered(mer)
        for name, (count, amount) in transactions(txn).items():
            con.execute("INSERT INTO fact_state_quarter VALUES (?,?,?,?,?,?)",
                        (qid, states[name], count, amount, users.get(name), merchants.get(name)))

        for name, folder in folders.items():
            cat = root / "aggregated/transaction/country/india/state" / folder / rel
            for row in read(cat)["transactionData"]:
                con.execute("INSERT INTO fact_category VALUES (?,?,?,?)",
                            (qid, states[name], row["name"], row["paymentInstruments"][0]["count"]))

            files = [root / "map" / hover.format(m) / "state" / folder / rel
                     for m in ("transaction", "user", "merchant")]
            users_d, merchants_d = registered(files[1]), registered(files[2])
            for district, (count, amount) in transactions(files[0]).items():
                k = (states[name], district)
                if k not in districts:
                    districts[k] = len(districts) + 1
                    label = district.removesuffix(" district").title()
                    con.execute("INSERT INTO dim_district VALUES (?,?,?)",
                                (districts[k], states[name], label))
                con.execute("INSERT INTO fact_district_quarter VALUES (?,?,?,?,?,?)",
                            (qid, districts[k], count, amount,
                             users_d.get(district), merchants_d.get(district)))
    con.commit()
    return con


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pulse", default="pulse")
    ap.add_argument("--db", default="pulse.db")
    a = ap.parse_args()
    con = build(a.pulse, a.db)
    for t in ("dim_quarter", "dim_state", "dim_district", "fact_state_quarter",
              "fact_category", "fact_district_quarter"):
        print(f"{t:24}{con.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0]:>8}")
