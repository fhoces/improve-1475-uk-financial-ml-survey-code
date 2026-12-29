## Improvement log (2026-12-29)

- Route 3 (key data private, method described): survey answers of regulated firms to the Bank of England and the FCA, not public. Search on 29 December (two GitHub searches, DataCite): nothing new.
- Built: code from a file of firm answers (one row per response, 71 firms) to the headline share (Chart 1, executive summary), stage shares (Charts 3 and 4), medians and growth (Chart 2) and the strategy share (Figure 1). Python, standard library only.
- Switches with their place in the report: user definition (any application at any stage, or a yes or no answer), base (all respondents or answered), weights (none or inverse response rate), unit (response or corporate group), stage shares (pooled or mean), median base, growth (ratio of medians or median of ratios), strategy base (users or all respondents).
- Checks: 27 passed (8-firm file computed by hand; separate recount on a made-up 71-firm file; clean-copy rerun identical). Five planted errors all caught.
- Report's own numbers as tests only: Chart 1 counts 51 of 71 through the code give 71.8, printed 72; section 1.2 counts add up.
- Diagnostic: Figure 1's sector shares (for example 83 percent of non-bank lenders) fit neither base that Chart 1 gives; the strategy base is likely firms that answered that question, not stated.
- Level 4, mark "our code, never run on the authors' data". Second check still to come.

## Second check (2026-12-29)

- Own version written from the report before the code was opened (clock 04:28:40). It agrees with ours on every output of the made-up 71-firm file: headline 43 of 71 = 60.563, stage shares, medians and growth by sector, strategy share 82.927 (41 answering users).
- Clean-copy run: same made-up file, same results.tsv, same 27 checks. Builder's five planted errors caught; of five planted by the checker, four caught (inverted weights, wrong median base, blanks in the strategy base, blanks in the stage pool). Missed: under the non-default switch one_per_group, a group counted as a user only if every member is (the 8-firm file has no group that mixes users and non-users). A test gap on a side switch, no wrong number.
- "Using or developing" as any application at any of the five stages: supported by section 2.2 (stages (i) and (ii) are proof of concept and research), not stated; the direct yes or no answer is a switch. Neither reading is established.
- Strategy base: the overall 79% fits all respondents (56 of 71) and no whole count of the 51 users; sector shares fit neither base. The default (users, executive summary) is a choice, not an error; the report could add the overall result.
- Chart 2 median base: insurance in three years reads 52.5, a half value, which needs an even count (12 users, not 15 respondents): supports the default "users".
- The 51 of 71 test is labelled a test of printed counts, never a level. No printed target in code/ or the generator. Chart 1 counts read again from the image: right (FMIs 13, investment 10).
- Filing: tools/improvement_repo.py copies scratch/ (chart images of the report): run it with --skip scratch.
- No error fixed, nothing moved. Level 4 stands, mark "our code, never run on the authors' data".
