"""Made-up file of firm answers in the layout the report implies. Usage: python3 test/make_fake.py <out folder> [seed]

71 responses (section 1.2), split by regulator (Bank 51, FCA 20, section 1.2) and by the five sectors of Table A in the sizes of the
respondent bars of Chart 1 (the sample's composition). Whether a firm uses ML, its application counts, plans and strategy are random
draws: no printed share, median or count of users is used. Blanks, a few corporate groups, firms with proof-of-concept work only, and a
few self-reports that disagree with the application counts are included on purpose."""
import csv
import os
import random
import sys

SECTORS = [  # sector, regulator, number of responses
    ("Banking", "Bank", 28), ("Insurance", "Bank", 15), ("FMIs, payments and other", "Bank", 8),
    ("FMIs, payments and other", "FCA", 5), ("Investment and capital markets", "FCA", 10), ("Non-bank lending", "FCA", 5),
]
COLS = ["firm_id", "group_id", "regulator", "sector", "size", "uses_ml", "apps_poc", "apps_rnd", "apps_pilot", "apps_deployed",
        "apps_critical", "apps_1y", "apps_3y", "has_strategy"]
SCALE = {"Banking": 30, "Insurance": 15, "FMIs, payments and other": 3, "Investment and capital markets": 5, "Non-bank lending": 4}


def make(seed):
    rnd = random.Random(seed)
    p_use = {s: rnd.uniform(0.35, 0.95) for s in SCALE}
    rows, i = [], 0
    for sector, reg, n in SECTORS:
        for _ in range(n):
            i += 1
            fid = f"F{i:03d}"
            group = fid
            if sector == "Banking" and i > 1 and rnd.random() < 0.15:  # a second bank of the same corporate group
                group = rows[-1]["group_id"]
            size = rnd.choices(["large", "medium", "small"], [0.6, 0.3, 0.1])[0]
            user = rnd.random() < p_use[sector]
            if user:
                total = max(1, int(rnd.lognormvariate(0, 1.0) * SCALE[sector]))
                if rnd.random() < 0.08:  # proof-of-concept work only
                    st = [total, 0, 0, 0, 0]
                else:
                    w = [rnd.random() * a for a in (0.6, 0.5, 1.0, 5.0, 1.5)]
                    st = [int(total * x / sum(w)) for x in w]
                    st[3] += total - sum(st)
                y1 = int(total * rnd.uniform(1.0, 2.0))
                y3 = int(y1 * rnd.uniform(1.0, 3.0))
                strat = rnd.choices(["Y", "N", ""], [0.75, 0.2, 0.05])[0]
                uses = "Y" if rnd.random() > 0.04 else "N"  # a rare self-report that disagrees
            else:
                st = [0] * 5 if rnd.random() > 0.1 else [None] * 5
                y1 = 0 if rnd.random() > 0.3 else rnd.randint(1, 3)
                y3 = y1 + rnd.randint(0, 4)
                strat = rnd.choices(["N", "Y", ""], [0.8, 0.05, 0.15])[0]
                uses = rnd.choices(["N", "", "Y"], [0.85, 0.1, 0.05])[0]
            if rnd.random() < 0.06:
                y1 = None
            if rnd.random() < 0.06:
                y3 = None
            rows.append({"firm_id": fid, "group_id": group, "regulator": reg, "sector": sector, "size": size, "uses_ml": uses,
                         **{c: ("" if v is None else v) for c, v in zip(COLS[6:11], st)},
                         "apps_1y": "" if y1 is None else y1, "apps_3y": "" if y3 is None else y3, "has_strategy": strat})
    rnd.shuffle(rows)  # the file is not sorted by sector
    return rows


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    out = argv[1]
    seed = int(argv[2]) if len(argv) > 2 else 1475
    os.makedirs(out, exist_ok=True)
    rows = make(seed)
    with open(os.path.join(out, "firms.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows, seed {seed}")


if __name__ == "__main__":
    main(sys.argv)
