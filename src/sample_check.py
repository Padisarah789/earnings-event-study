"""Draw a random sample of events to check by hand against company sources.

Events already listed in data/corrections.csv are excluded, because they
have been checked. The seed is fixed, so the same events and corrections
always give the same sample. Adding rows to corrections.csv changes the
pool, and therefore the sample.

Run after src/build_events.py:  python src/sample_check.py
"""

import random

import duckdb

from config import CORRECTIONS_CSV, DB_PATH

SEED = 42
SAMPLE_SIZE = 5


def main() -> None:
    con = duckdb.connect(str(DB_PATH), read_only=True)
    # Day 0 comes from event_days. The fixed sort order is needed for the
    # seed to be reproducible.
    pool = con.execute("""
        SELECT e.ticker, e.announce_date, e.timing, d.day0
        FROM events e
        LEFT JOIN event_days d USING (ticker, announce_date)
        WHERE NOT EXISTS (
            SELECT 1
            FROM read_csv(?, header = true, all_varchar = true) c
            WHERE c.ticker = e.ticker
              AND CAST(c.announce_date AS DATE) = e.announce_date
        )
        ORDER BY e.ticker, e.announce_date
    """, [str(CORRECTIONS_CSV)]).fetchall()
    con.close()

    sample = sorted(random.Random(SEED).sample(pool, SAMPLE_SIZE))

    print(f"{SAMPLE_SIZE} random events from {len(pool)} not yet checked (seed {SEED})\n")
    print(f"{'ticker':<8}{'announce_date':<16}{'timing':<8}day0")
    for ticker, announce_date, timing, day0 in sample:
        day0_text = f"{day0:%Y-%m-%d %a}" if day0 else "missing"
        print(f"{ticker:<8}{announce_date:%Y-%m-%d %a}  {timing or 'missing':<8}{day0_text}")


if __name__ == "__main__":
    main()
