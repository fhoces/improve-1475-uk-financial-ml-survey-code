# Improvement of "Machine Learning in UK Financial Services" (Bank of England and Financial Conduct Authority, 2022)

Web report of 11 October 2022, https://www.bankofengland.co.uk/report/2022/machine-learning-in-uk-financial-services

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the
report by the census project, that goes from a file of firms' survey answers to the headline share of firms that use or develop machine
learning, the shares by sector and by stage of the main charts, the medians of Chart 2 and the strategy share, with tests on made-up files.
Everything is in `improved/`. It holds none of the authors' materials and no data.

## Where to get the original materials

- **The report**: https://www.bankofengland.co.uk/report/2022/machine-learning-in-uk-financial-services. No code or data were published.
- **Survey answers**: the answers of regulated firms to the two regulators, not public.

## Running

Python 3, standard library only. From `improved/`:

    python3 test/make_fake.py <folder> 1475          # a made-up file of 71 firms
    python3 code/run_all.py <folder> <output folder> # all shares, written to results.tsv
    python3 test/run_tests.py code out/checks.txt    # checks
    python3 test/plant_errors.py out/planted.txt     # planted errors
