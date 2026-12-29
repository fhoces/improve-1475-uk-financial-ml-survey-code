"""Plant five errors of the kinds the report invites, each in a fresh copy of code/, and check that run_tests.py fails on each.
Usage: python3 test/plant_errors.py [<output file>]. Exit status 1 when a planted error is not caught."""
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(HERE, "..", "code")
PLANTS = [
    ("P1 base = ML users instead of all respondents (wrong filter)", "mlshares.py",
     '        if b == "answered" and s is None:\n            continue',
     '        if (b == "answered" and s is None) or not s:\n            continue'),
    ("P2 firms with proof-of-concept work only not counted as users (wrong definition)", "mlshares.py",
     "        return None if n is None else n > 0",
     "        return None if n is None else n - (r['stages'][0] or 0) > 0"),
    ("P3 stage shares as mean of firm shares while the switch says pooled (wrong aggregation)", "mlshares.py",
     [('        if mode == "pooled":', '        if mode == "pooled_off":'),
      ('        elif mode == "mean_of_firm_shares":', '        elif mode in ("mean_of_firm_shares", "pooled"):')]),
    ("P4 sector read from the regulator column (wrong key)", "mlshares.py",
     '"sector": r[C["sector"]].strip(),', '"sector": r[C["regulator"]].strip(),'),
    ("P5 median of firm ratios while the switch says ratio of medians (wrong aggregation)", "mlshares.py",
     [('        if gmode == "ratio_of_medians":', '        if gmode == "ratio_of_medians_off":'),
      ('        elif gmode == "median_of_ratios":', '        elif gmode in ("median_of_ratios", "ratio_of_medians"):')]),
]


def main(argv):
    lines = []
    bad = 0
    for plant in PLANTS:
        name, fname = plant[0], plant[1]
        pairs = plant[2] if len(plant) == 3 else [(plant[2], plant[3])]
        d = tempfile.mkdtemp()
        shutil.copytree(CODE, os.path.join(d, "code"))
        f = os.path.join(d, "code", fname)
        s = open(f).read()
        if any(s.count(old) != 1 for old, _ in pairs):
            lines.append(f"NOT PLANTED\t{name}\ttext not found once")
            bad += 1
            continue
        for old, new in pairs:
            s = s.replace(old, new)
        open(f, "w").write(s)
        p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "run_tests.py"), os.path.join(d, "code")], capture_output=True, text=True)
        fails = [l.split("\t")[1] for l in p.stdout.splitlines() if l.startswith("FAIL")]
        caught = p.returncode != 0 and bool(fails)  # a crash without a FAIL line does not count as caught
        bad += not caught
        lines.append(f"{'CAUGHT' if caught else 'MISSED'}\t{name}\t{len(fails)} checks failed: {'; '.join(fails[:4])}")
        shutil.rmtree(d)
    txt = "\n".join(lines) + "\n"
    if len(argv) > 1:
        open(argv[1], "w").write(txt)
    print(txt, end="")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv)
