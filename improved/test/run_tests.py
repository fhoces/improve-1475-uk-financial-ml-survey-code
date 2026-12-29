"""All checks of the build. Usage: python3 test/run_tests.py [<code folder>] [<checks file>]
The code folder defaults to ../code; plant_errors.py points it at altered copies. Exit status 1 when any check fails.
Printed numbers of the report appear only here (section 3), as tests of steps run on values the report prints."""
import copy
import csv
import json
import os
import statistics
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "..", "code")
CHECKS = sys.argv[2] if len(sys.argv) > 2 else None
sys.path.insert(0, CODE)
import mlshares  # noqa: E402

BASE = json.load(open(os.path.join(CODE, "settings.json")))
results = []


def check(name, ok, detail):
    results.append(("PASS" if ok else "FAIL", name, detail))


def diag(name, detail):
    results.append(("DIAG", name, detail))


def sw(**kw):
    s = copy.deepcopy(BASE)
    for k, v in kw.items():
        s[k]["value"] = v
    return s


def fx(x, nd):
    return "None" if x is None else f"{x:.{nd}f}"


def near(a, b, tol=5e-6):
    return a is not None and b is not None and abs(a - b) < tol


# 1. Tiny file of 8 firms against values computed by hand (written out in the comments of the build log).
tiny = mlshares.read_rows(os.path.join(HERE, "tiny.csv"), BASE)
wB, wF = 73 / 51, 95 / 20
HEAD = {
    "default": ({}, 50.0, 4, 8),
    "answered": ({"share_base": "answered"}, 100 * 4 / 7, 4, 7),
    "self_report": ({"user_definition": "self_report"}, 62.5, 5, 8),
    "self_report answered": ({"user_definition": "self_report", "share_base": "answered"}, 100 * 5 / 7, 5, 7),
    "weighted": ({"weights": "inverse_response_rate"}, 100 * (3 * wB + wF) / (5 * wB + 3 * wF), 4, 8),
    "one_per_group": ({"unit": "one_per_group"}, 100 * 3 / 7, 3, 7),
}
for case, (s, e, nu, nb) in HEAD.items():
    h = mlshares.headline(tiny, sw(**s))
    check(f"tiny headline {case}", near(h["share"], e) and h["users"] == nu and h["base"] == nb,
          f"ours {fx(h['share'], 6)} ({h['users']} of {h['base']}) hand {fx(e, 6)} ({nu} of {nb})")
c1 = mlshares.chart1(tiny, BASE)
hand_c1 = {"Banking": (2, 0), "Insurance": (1, 1), "Non-bank lending": (1, 0), "Investment and capital markets": (0, 1),
           "FMIs, payments and other": (0, 2)}
check("tiny chart1 by sector", all((c1[k]["users"], c1[k]["non_users"]) == v for k, v in hand_c1.items()),
      f"ours {[(k, c1[k]['users'], c1[k]['non_users']) for k in hand_c1]} hand {list(hand_c1.items())}")
st = mlshares.stage_shares(tiny, BASE)
hand = [15.0, 0.0, 15.0, 50.0, 20.0]
got = [st["All"][c] for c in BASE["columns"]["stages"]]
check("tiny stages pooled All", all(near(a, b) for a, b in zip(got, hand)) and near(st["All"]["in_deployment"], 70.0)
      and near(st["All"]["pre_deployment"], 15.0), f"ours {got} in_dep {st['All']['in_deployment']} hand {hand} in_dep 70")
check("tiny stages pooled Banking in_deployment", near(st["Banking"]["in_deployment"], 100 * 11 / 14),
      f"ours {fx(st['Banking']['in_deployment'], 6)} hand {fx(100 * 11 / 14, 6)}")
st2 = mlshares.stage_shares(tiny, sw(stage_share="mean_of_firm_shares"))
hand2 = [27.5, 0.0, 11.25, 43.75, 17.5]
got2 = [st2["All"][c] for c in BASE["columns"]["stages"]]
check("tiny stages mean_of_firm_shares All", all(near(a, b) for a, b in zip(got2, hand2)), f"ours {got2} hand {hand2}")
m = mlshares.medians(tiny, BASE)["All"]
check("tiny medians users", (m["now"], m["in_1y"], m["in_3y"]) == (4, 4.5, 12) and near(m["growth_3y"], 3.0),
      f"ours {m['now']},{m['in_1y']},{m['in_3y']},{m['growth_3y']} hand 4,4.5,12,3.0")
m = mlshares.medians(tiny, sw(growth="median_of_ratios"))["All"]
check("tiny medians median_of_ratios", near(m["growth_3y"], 2.5), f"ours {m['growth_3y']} hand 2.5")
m = mlshares.medians(tiny, sw(median_base="all_respondents"))["All"]
check("tiny medians all_respondents", (m["now"], m["in_1y"], m["in_3y"]) == (1, 3, 6) and near(m["growth_3y"], 6.0),
      f"ours {m['now']},{m['in_1y']},{m['in_3y']},{m['growth_3y']} hand 1,3,6,6.0")
s = mlshares.strategy(tiny, BASE)["All"]
check("tiny strategy users", near(s["share"], 200 / 3) and s["n"] == 3, f"ours {fx(s['share'], 6)} n {s['n']} hand 66.666667 n 3")
s = mlshares.strategy(tiny, sw(strategy_base="all_respondents"))["All"]
check("tiny strategy all_respondents", near(s["share"], 50.0) and s["n"] == 6, f"ours {fx(s['share'], 6)} n {s['n']} hand 50 n 6")
check("rounding half up", mlshares.round_pct(71.5) == 72 and mlshares.round_pct(72.4999) == 72, "71.5 -> 72, 72.4999 -> 72")

# 2. Made-up file of 71 firms: the code against a separate recount written here, and invariants.
tmp = tempfile.mkdtemp()
subprocess.run([sys.executable, "-I", os.path.join(HERE, "make_fake.py"), tmp, "1475"], check=True, capture_output=True)
raw = list(csv.DictReader(open(os.path.join(tmp, "firms.csv"))))
rows = mlshares.read_rows(os.path.join(tmp, "firms.csv"), BASE)
R = mlshares.compute(rows, BASE)
stg = BASE["columns"]["stages"]


def napps(r):
    v = [r[c] for c in stg if r[c] != ""]
    return sum(float(x) for x in v) if v else None


users = [r for r in raw if (napps(r) or 0) > 0]
check("made-up: 71 rows read", len(rows) == 71, f"ours {len(rows)} file {len(raw)}")
check("made-up headline = separate recount", near(R["headline"]["share"], 100 * len(users) / len(raw)),
      f"ours {fx(R['headline']['share'], 6)} recount {fx(100 * len(users) / len(raw), 6)}")
c1 = R["chart1"]
check("made-up chart1 adds to 71 and to the headline's users",
      sum(d["users"] + d["non_users"] for d in c1.values()) == 71 and sum(d["users"] for d in c1.values()) == R["headline"]["users"],
      f"total {sum(d['users'] + d['non_users'] for d in c1.values())}, users {sum(d['users'] for d in c1.values())} vs {R['headline']['users']}")
by = {}
for r in users:
    by.setdefault(r["sector"], []).append(r)
ok = True
for sec in ["All"] + BASE["sectors"]["list"]:
    rs = users if sec == "All" else by.get(sec, [])
    tot = [sum(float(r[c] or 0) for r in rs) for c in stg]
    T = sum(tot)
    if T == 0:
        continue
    ours = [R["stages"][sec][c] for c in stg]
    ok &= all(near(a, 100 * t / T) for a, t in zip(ours, tot)) and near(sum(ours), 100.0)
check("made-up stage shares = separate recount, add to 100, every sector", ok, "pooled shares of applications")
y3 = [float(r["apps_3y"]) for r in users if r["apps_3y"] != ""]
nw = [napps(r) for r in users]
check("made-up median growth = separate recount", near(R["medians"]["All"]["growth_3y"], statistics.median(y3) / statistics.median(nw)),
      f"ours {fx(R['medians']['All']['growth_3y'], 6)} recount {fx(statistics.median(y3) / statistics.median(nw), 6)}")
ans = [r for r in users if r["has_strategy"] in ("Y", "N")]
check("made-up strategy share = separate recount",
      near(R["strategy"]["All"]["share"], 100 * sum(r["has_strategy"] == "Y" for r in ans) / len(ans)),
      f"ours {fx(R['strategy']['All']['share'], 6)} recount {fx(100 * sum(r['has_strategy'] == 'Y' for r in ans) / len(ans), 6)}")
for name, s in [("self_report", {"user_definition": "self_report"}), ("answered", {"share_base": "answered"}),
                ("weighted", {"weights": "inverse_response_rate"}), ("one_per_group", {"unit": "one_per_group"})]:
    h = mlshares.headline(rows, sw(**s))
    diag(f"made-up headline, switch {name}", f"{fx(h['share'], 3)} ({h['users']} of {h['base']}) vs default {fx(R['headline']['share'], 3)}")

# 3. Tests on the report's own printed numbers (a test, not a level).
C1_USERS = {"Banking": 18, "Insurance": 12, "FMIs, payments and other": 8, "Investment and capital markets": 8, "Non-bank lending": 5}
C1_RESP = {"Banking": 28, "Insurance": 15, "FMIs, payments and other": 13, "Investment and capital markets": 10, "Non-bank lending": 5}
f = os.path.join(tmp, "printed")
os.makedirs(f)
with open(os.path.join(f, "firms.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["firm_id", "group_id", "regulator", "sector", "size", "uses_ml"] + stg + ["apps_1y", "apps_3y", "has_strategy"])
    k = 0
    for sec, n in C1_RESP.items():
        for j in range(n):
            k += 1
            u = j < C1_USERS[sec]
            w.writerow([f"P{k}", "", "Bank", sec, "", "Y" if u else "N", 0, 0, 0, 1 if u else 0, 0, "", "", ""])
h = mlshares.headline(mlshares.read_rows(os.path.join(f, "firms.csv"), BASE), BASE)
check("T1 Chart 1 counts through our code give the printed 72", mlshares.round_pct(h["share"]) == 72 and h["base"] == 71,
      f"ours {fx(h['share'], 3)} ({h['users']} of {h['base']}), whole {mlshares.round_pct(h['share'])}; printed 72 of 71 firms")
check("T2 section 1.2 counts add", 51 + 20 == 71 and 48 + 17 + 8 == 73 and 73 + 95 == 168 and round(100 * 71 / 168) == 42
      and round(100 * 51 / 73) == 70 and round(100 * 20 / 95) == 21, "51+20=71; 48+17+8=73; 73+95=168; 42%, 70%, 21% rates")
check("T3 section 2.2 stage shares add", 65 + 14 == 79 and 100 - 79 - 10 == 11, "65+14=79; pre-deployment 10 leaves 11 for pilot")
FIG1 = {"Insurance": 100, "Non-bank lending": 83, "Banking": 78, "Investment and capital markets": 70, "FMIs, payments and other": 60}
for base_name, B in [("ML users (Chart 1)", C1_USERS), ("all respondents (Chart 1)", C1_RESP)]:
    fit = {s: any(mlshares.round_pct(100 * kk / B[s]) == p for kk in range(B[s] + 1)) for s, p in FIG1.items()}
    tot = sum(B.values())
    fit["All"] = any(mlshares.round_pct(100 * kk / tot) == 79 for kk in range(tot + 1))
    diag(f"T4 Figure 1 shares possible over {base_name}", ", ".join(f"{s}: {'yes' if v else 'no'}" for s, v in fit.items()))

# 4. Clear stops.
bad = os.path.join(tmp, "bad")
os.makedirs(bad)
open(os.path.join(bad, "firms.csv"), "w").write("firm_id,sector\nF1,Banking\n")
for name, d in [("missing column", bad), ("missing file", os.path.join(tmp, "none"))]:
    p = subprocess.run([sys.executable, "-I", os.path.join(CODE, "run_all.py"), d, os.path.join(tmp, "o")], capture_output=True, text=True)
    check(f"clear stop on {name}", p.returncode != 0 and "STOP" in p.stderr, p.stderr.strip().replace(tmp, "<temporary folder>")[:120])

txt = "\n".join("\t".join(r) for r in results) + "\n"
if CHECKS:
    open(CHECKS, "w").write(txt)
print(txt, end="")
nf = sum(r[0] == "FAIL" for r in results)
print(f"{sum(r[0] == 'PASS' for r in results)} passed, {nf} failed, {sum(r[0] == 'DIAG' for r in results)} diagnostics")
sys.exit(1 if nf else 0)
