# Improvement report: Machine learning in UK financial services (2022 survey), code for the survey shares

| | |
|---|---|
| Study | Machine learning in UK financial services |
| Authors | Bank of England and Financial Conduct Authority, 2022 |
| Version used | Web report of 11 October 2022, https://www.bankofengland.co.uk/report/2022/machine-learning-in-uk-financial-services |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6: code written from the report's methodology, tested on made-up files; mark "our code, never run on the authors' data" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 3.70 dollars at API list prices: 1.99 for the searches, the code and its checks and 1.71 for the second check and this repository |

## 1. Summary
The report gives shares of the 71 responding firms, but no code or data: the answers are firms' private answers to their supervisors. This repository adds code that goes from a file of firm answers, in the layout the report implies, to the headline (72 percent of responding firms use or develop machine learning) and to the shares of Charts 1 to 4 and Figure 1, with every choice the report leaves open as a named switch. The code was tested on made-up files with planted errors and has never run on the real answers, so the new score says that the method is now written as runnable code, not that the result was reproduced.

## 2. What the authors published
The web report only: text, 24 charts and figures as images, and a methodology section (1.2). No questionnaire, no data, no code, no chart data. Places searched: the report page and its links, the Bank's AI Public-Private Forum page, the Financial Conduct Authority's research note page, GitHub, Zenodo, Hugging Face, and two web searches (22 December 2026, the census project's intake: nothing); two GitHub searches by title and the DataCite index by title, authors and identifier (29 December 2026: nothing). OSF, Harvard Dataverse and openICPSR could not be searched directly on 22 December (server errors); the DataCite index covers the last two.

## 3. What was improved
`improved/code/` holds the computation. It reads one row per responding firm and computes: the share of responding firms that use or develop machine learning, overall and as counts by the five sectors of Table A (Chart 1); the share of machine-learning applications at each of the five stages of section 2.2, overall and by sector, with "in deployment" and "pre-deployment" as the report groups them (Charts 3 and 4); the median number of applications per firm now, in one year and in three years, and the three-year growth (Chart 2); and the share of firms with an overall machine-learning strategy (Figure 1). One command runs it all.

`improved/code/settings.json` holds every open choice, each with its place in the report. `improved/test/` holds a generator of made-up files of 71 firms, a small file of 8 firms with values computed by hand, the tests, and a script that plants errors.

## 4. How it was checked
All checks were run by the builder; a second check by a new agent is still to come.
- Small file of 8 firms: 15 checks against values computed by hand, for the default settings and for each switch. All passed.
- Made-up file of 71 firms: the headline, stage shares, median growth and strategy share agree with a separate recount written in the test; Chart 1's counts add to 71 and to the headline's users. All passed.
- The report's own numbers, as tests only: Chart 1's counts (51 users of 71, read from the chart and its text alternative) run through the code give 71.8, which rounds to the printed 72. The counts of section 1.2 add up (51 + 20 = 71; 73 + 95 = 168 firms sent the survey). The stage shares of section 2.2 add up.
- Five planted errors (base of users instead of respondents; firms with only proof-of-concept work dropped; stage shares averaged over firms; sector read from the wrong column; median of firm ratios instead of the ratio of medians): all five caught.
- The whole run repeated from a clean copy gave the same files and the same check results.

## 5. What it does not do
It does not reproduce any number of the report: the firms' answers are not public. Results on made-up files mean nothing about UK financial services. It does not cover Charts 5 to 24 (business areas, internal and external implementation, cloud, providers, governance, benefits, risks, constraints, methods, validation, complexity) or the case studies. It does not compare with the 2019 survey.

## 6. Choices the paper does not state
- Who counts as using or developing machine learning: default, a firm that reports at least one application at any of the five stages (proof of concept counts as developing); option, a direct yes or no answer. The questionnaire is not published.
- Base of the headline: default, all 71 responding firms ("firms that responded to the survey"); option, those that answered the question.
- Weights: default none (none are stated, and section 1.2 says the sample is not representative); option, the inverse of each regulator's response rate.
- Unit: default, each response; option, one per corporate group.
- Stage shares: default, applications pooled over firms ("79% of ML applications"); option, the mean of firm shares.
- Median of Chart 2: default over firms that use machine learning; option over all respondents. Growth: default, ratio of medians (it gives the insurance "+163%" from the values read off Chart 2); option, median of firm ratios.
- Base of the strategy share: default, firms that use machine learning (executive summary); option, all respondents (section 3.1). The report states both. A test shows that the printed sector shares of Figure 1 cannot all be whole-number shares of either base as Chart 1 gives them (for example 83 percent of 5 non-bank lenders), so Figure 1 likely uses the firms that answered that question, which the report does not give.
- The details are in `improved/out/choices.tsv`.

## 7. How to get the data
The answers belong to the Bank of England and the Financial Conduct Authority, which received them from regulated firms in their supervisory role. No public access exists. A researcher with access would map the real column names in `settings.json`. The repository holds no data; the made-up files are made by the generator.

## 8. How to run it
Python 3 (standard library only). From `improved/`:
- `python3 test/make_fake.py <folder> 1475` writes a made-up file of 71 firms.
- `python3 code/run_all.py <folder> <output folder>` computes everything and writes `results.tsv`.
- `python3 test/run_tests.py code out/checks.txt` runs all checks; `python3 test/plant_errors.py out/planted.txt` plants the five errors.

## 9. Files
`original/`: nothing (the authors published no code or data). `improved/code/`: `run_all.py`, `mlshares.py`, `settings.json`. `improved/test/`: `make_fake.py`, `tiny.csv`, `run_tests.py`, `plant_errors.py`. `improved/out/`: `checks.txt`, `planted.txt`, `choices.tsv`, and the run on a made-up file (`made-up-run/`). `improved/inputs/SOURCES.tsv`: no input; the report page with its hash.
