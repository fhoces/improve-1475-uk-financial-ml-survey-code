"""Shares of the 2022 Bank of England and FCA survey of machine learning in UK financial services, from a file of firm answers.

Our code, written from the report's text (sections 1.2, 2.1, 2.2, 3.1, Charts 1 to 4, Figure 1). Never run on the authors' data,
which are private. Every open choice is read from settings.json."""
import csv
import statistics
import sys
from decimal import Decimal, ROUND_HALF_UP


def stop(msg):
    sys.exit("STOP: " + msg)


def round_pct(x):
    return int(Decimal(repr(x)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def _num(v):
    v = (v or "").strip()
    if v == "":
        return None
    try:
        f = float(v)
    except ValueError:
        stop(f"not a number: {v!r}")
    if f < 0:
        stop(f"negative count: {v!r}")
    return f


def _yn(v, S):
    v = (v or "").strip()
    if v in S["yes_values"]:
        return True
    if v in S["no_values"]:
        return False
    return None


def read_rows(path, S):
    C = S["columns"]
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        need = [C["firm"], C["group"], C["regulator"], C["sector"], C["uses_ml"], C["apps_1y"], C["apps_3y"], C["strategy"]] + C["stages"]
        missing = [c for c in need if c not in (rd.fieldnames or [])]
        if missing:
            stop(f"columns missing in {path}: {missing}")
        rows = []
        for r in rd:
            st = [_num(r[c]) for c in C["stages"]]
            rows.append({
                "firm": r[C["firm"]].strip(),
                "group": r[C["group"]].strip() or r[C["firm"]].strip(),
                "regulator": r[C["regulator"]].strip(),
                "sector": r[C["sector"]].strip(),
                "uses": _yn(r[C["uses_ml"]], S),
                "stages": st,
                "apps_1y": _num(r[C["apps_1y"]]),
                "apps_3y": _num(r[C["apps_3y"]]),
                "strategy": _yn(r[C["strategy"]], S),
            })
    ids = [r["firm"] for r in rows]
    if len(set(ids)) != len(ids):
        stop("duplicate firm ids")
    return rows


def _sum_none(vals):
    got = [v for v in vals if v is not None]
    return sum(got) if got else None


def _any_none(vals):
    got = [v for v in vals if v is not None]
    return any(got) if got else None


def units(rows, S):
    """One unit per response, or one per corporate group (switch 'unit')."""
    u = S["unit"]["value"]
    if u == "response":
        return [dict(r) for r in rows]
    if u != "one_per_group":
        stop(f"unknown unit {u}")
    by = {}
    for r in rows:
        by.setdefault(r["group"], []).append(r)
    out = []
    for g, rs in by.items():
        sectors = sorted({r["sector"] for r in rs})
        out.append({
            "firm": g, "group": g, "regulator": rs[0]["regulator"],
            "sector": sectors[0] if len(sectors) == 1 else rs[0]["sector"],
            "uses": _any_none([r["uses"] for r in rs]),
            "stages": [_sum_none([r["stages"][i] for r in rs]) for i in range(len(rs[0]["stages"]))],
            "apps_1y": _sum_none([r["apps_1y"] for r in rs]),
            "apps_3y": _sum_none([r["apps_3y"] for r in rs]),
            "strategy": _any_none([r["strategy"] for r in rs]),
        })
    return out


def apps_now(r):
    return _sum_none(r["stages"])


def user_status(r, S):
    """True, False, or None (no answer), by switch 'user_definition'."""
    d = S["user_definition"]["value"]
    if d == "any_application":
        n = apps_now(r)
        return None if n is None else n > 0
    if d == "self_report":
        return r["uses"]
    stop(f"unknown user_definition {d}")


def weight(r, S):
    w = S["weights"]["value"]
    if w == "none":
        return 1.0
    if w == "inverse_response_rate":
        rr = S["weights"]["response_rates"].get(r["regulator"])
        if not rr:
            stop(f"no response rate for regulator {r['regulator']!r}")
        return rr[1] / rr[0]
    stop(f"unknown weights {w}")


def headline(rows, S):
    """Share of units that use or develop ML, in percent, with its counts."""
    U = units(rows, S)
    b = S["share_base"]["value"]
    if b not in ("all_respondents", "answered"):
        stop(f"unknown share_base {b}")
    num = den = 0.0
    n_users = n_base = 0
    for r in U:
        s = user_status(r, S)
        if b == "answered" and s is None:
            continue
        w = weight(r, S)
        den += w
        n_base += 1
        if s:
            num += w
            n_users += 1
    if den == 0:
        stop("empty base for the headline")
    return {"share": 100 * num / den, "users": n_users, "base": n_base}


def chart1(rows, S):
    """Users and non-users by sector (Chart 1). Blank or unknown sectors are listed apart."""
    U = units(rows, S)
    out = {s: {"users": 0, "non_users": 0} for s in S["sectors"]["list"]}
    out["(other or blank)"] = {"users": 0, "non_users": 0}
    for r in U:
        k = r["sector"] if r["sector"] in out else "(other or blank)"
        out[k]["users" if user_status(r, S) else "non_users"] += 1
    return out


def _groups(U, S):
    g = {"All": list(U)}
    for s in S["sectors"]["list"]:
        g[s] = [r for r in U if r["sector"] == s]
    return g


def stage_shares(rows, S):
    """Share of ML applications at each stage, all and by sector (Charts 3 and 4), in percent."""
    U = [r for r in units(rows, S) if user_status(r, S)]
    labels = S["columns"]["stages"]
    mode = S["stage_share"]["value"]
    out = {}
    for name, rs in _groups(U, S).items():
        if mode == "pooled":
            tot = [sum((r["stages"][i] or 0) for r in rs) for i in range(len(labels))]
            T = sum(tot)
            sh = [100 * t / T if T else None for t in tot]
        elif mode == "mean_of_firm_shares":
            per = []
            for r in rs:
                v = [x or 0 for x in r["stages"]]
                if sum(v):
                    per.append([100 * x / sum(v) for x in v])
            sh = [statistics.mean(p[i] for p in per) if per else None for i in range(len(labels))]
        else:
            stop(f"unknown stage_share {mode}")
        d = dict(zip(labels, sh))
        for gname, cols in S["stage_groups"].items():
            if gname.startswith("_"):
                continue
            d[gname] = None if sh[0] is None else sum(d[c] for c in cols)
        out[name] = d
    return out


def medians(rows, S):
    """Median number of ML applications now, in one year and in three years, and the growth (Chart 2)."""
    U = units(rows, S)
    base = S["median_base"]["value"]
    if base == "users":
        U = [r for r in U if user_status(r, S)]
    elif base == "all_respondents":
        U = [dict(r, stages=[x or 0 for x in r["stages"]]) for r in U]
    else:
        stop(f"unknown median_base {base}")
    gmode = S["growth"]["value"]
    out = {}
    for name, rs in _groups(U, S).items():
        now = [apps_now(r) for r in rs if apps_now(r) is not None]
        y1 = [r["apps_1y"] for r in rs if r["apps_1y"] is not None]
        y3 = [r["apps_3y"] for r in rs if r["apps_3y"] is not None]
        m = {"n": len(rs),
             "now": statistics.median(now) if now else None,
             "in_1y": statistics.median(y1) if y1 else None,
             "in_3y": statistics.median(y3) if y3 else None}
        if gmode == "ratio_of_medians":
            m["growth_3y"] = m["in_3y"] / m["now"] if m["now"] and m["in_3y"] is not None else None
        elif gmode == "median_of_ratios":
            rat = [r["apps_3y"] / apps_now(r) for r in rs if apps_now(r) and r["apps_3y"] is not None]
            m["growth_3y"] = statistics.median(rat) if rat else None
        else:
            stop(f"unknown growth {gmode}")
        out[name] = m
    return out


def strategy(rows, S):
    """Share with an overall ML strategy, all and by sector (Figure 1), in percent of those that answered."""
    U = units(rows, S)
    base = S["strategy_base"]["value"]
    if base == "users":
        U = [r for r in U if user_status(r, S)]
    elif base != "all_respondents":
        stop(f"unknown strategy_base {base}")
    out = {}
    for name, rs in _groups(U, S).items():
        ans = [r for r in rs if r["strategy"] is not None]
        out[name] = {"n": len(ans), "share": 100 * sum(r["strategy"] for r in ans) / len(ans) if ans else None}
    return out


def compute(rows, S):
    return {"headline": headline(rows, S), "chart1": chart1(rows, S), "stages": stage_shares(rows, S),
            "medians": medians(rows, S), "strategy": strategy(rows, S)}
