"""Run everything. Usage: python3 code/run_all.py <inputs folder> [<output folder>] [<settings.json>]

Reads <inputs folder>/<input_file of settings> (one row per responding firm), writes results.tsv to the output folder
(default: ../out next to this file) and prints the headline."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mlshares  # noqa: E402


def fmt(x, nd=3):
    return "" if x is None else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))


def main(argv):
    if len(argv) < 2:
        sys.exit(__doc__)
    inputs = argv[1]
    out = argv[2] if len(argv) > 2 else os.path.join(HERE, "..", "out")
    sp = argv[3] if len(argv) > 3 else os.path.join(HERE, "settings.json")
    S = json.load(open(sp))
    path = os.path.join(inputs, S["input_file"])
    if not os.path.exists(path):
        mlshares.stop(f"input file missing: {path}")
    rows = mlshares.read_rows(path, S)
    R = mlshares.compute(rows, S)
    os.makedirs(out, exist_ok=True)
    lines = ["output\tgroup\titem\tvalue\tn"]
    h = R["headline"]
    lines.append(f"headline\tAll\tshare using or developing ML (percent)\t{fmt(h['share'])}\t{h['base']}")
    lines.append(f"headline\tAll\tshare, whole percent\t{mlshares.round_pct(h['share'])}\t{h['base']}")
    lines.append(f"headline\tAll\tusers\t{h['users']}\t{h['base']}")
    for s, d in R["chart1"].items():
        lines.append(f"chart1\t{s}\tusers\t{d['users']}\t{d['users'] + d['non_users']}")
        lines.append(f"chart1\t{s}\tnon_users\t{d['non_users']}\t{d['users'] + d['non_users']}")
    for g, d in R["stages"].items():
        for k, v in d.items():
            lines.append(f"stages\t{g}\t{k}\t{fmt(v)}\t")
    for g, d in R["medians"].items():
        for k in ("now", "in_1y", "in_3y", "growth_3y"):
            lines.append(f"medians\t{g}\t{k}\t{fmt(d[k])}\t{d['n']}")
    for g, d in R["strategy"].items():
        lines.append(f"strategy\t{g}\tshare with overall ML strategy\t{fmt(d['share'])}\t{d['n']}")
    open(os.path.join(out, "results.tsv"), "w").write("\n".join(lines) + "\n")
    print(f"rows read: {len(rows)}; headline: {h['users']} of {h['base']} = {h['share']:.3f} percent "
          f"(whole percent {mlshares.round_pct(h['share'])}); switches: "
          + ", ".join(f"{k}={S[k]['value']}" for k in ("user_definition", "share_base", "weights", "unit", "stage_share",
                                                        "median_base", "growth", "strategy_base")))
    return R


if __name__ == "__main__":
    main(sys.argv)
