"""Data checks. Run `python src/build_db.py` first, then `pytest`."""
import json
import os
import sqlite3
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PULSE = Path(os.environ.get("PULSE_DIR", ROOT / "pulse"))


@pytest.fixture(scope="module")
def con():
    db = ROOT / "pulse.db"
    if not db.exists():
        pytest.skip("build the database first")
    return sqlite3.connect(db)


def one(con, sql):
    return con.execute(sql).fetchone()[0]


def test_every_state_has_every_quarter(con):
    assert one(con, "SELECT COUNT(*) FROM fact_state_quarter") == 36 * one(
        con, "SELECT COUNT(*) FROM dim_quarter")


def test_categories_add_up_to_state_totals(con):
    assert one(con, """SELECT COUNT(*) FROM fact_state_quarter f JOIN (
        SELECT quarter_id, state_id, SUM(txn_count) t FROM fact_category GROUP BY 1, 2) c
        USING (quarter_id, state_id) WHERE c.t <> f.txn_count""") == 0


def test_districts_add_up_to_state_totals(con):
    assert one(con, """SELECT COUNT(*) FROM fact_state_quarter f JOIN (
        SELECT quarter_id, state_id, SUM(txn_count) t
        FROM fact_district_quarter JOIN dim_district USING (district_id) GROUP BY 1, 2) d
        USING (quarter_id, state_id) WHERE d.t <> f.txn_count""") == 0


def test_registered_users_only_fall_where_we_know(con):
    """The source calls this a life-to-date count, so it should only rise.

    Ladakh drops by about 13,000 in 2026 Q3. That is in the source file, and it is
    listed in the README. Any new drop should fail this test.
    """
    drops = con.execute("""SELECT state, quarter_id FROM (
        SELECT state, quarter_id,
               users - LAG(users) OVER (PARTITION BY state_id ORDER BY quarter_id) AS change
        FROM fact_state_quarter JOIN dim_state USING (state_id)) WHERE change < 0""").fetchall()
    assert drops == [("Ladakh", 20263)]


def test_country_total_matches_source_file(con):
    src = PULSE / "data/aggregated/transaction/country/india/2026/3.json"
    if not src.exists():
        pytest.skip("source data not downloaded")
    rows = json.loads(src.read_text())["data"]["transactionData"]
    assert one(con, "SELECT SUM(txn_count) FROM fact_state_quarter WHERE quarter_id = 20263") == sum(
        r["paymentInstruments"][0]["count"] for r in rows)
