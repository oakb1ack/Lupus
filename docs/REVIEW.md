<!-- writing: allow long-page -->
# Independent review of Northern Range observations

Use this checklist for [issue #1](https://github.com/oakb1ack/Lupus/issues/1). One researcher should transcribe each source before opening the project comparison files. The other should reconcile the two readings. A defensible decision can be to leave a record unresolved.

## First pass · read the sources

For each row, record the source page, species, survey date, spatial boundary, count, units, method and uncertainty. Mark estimates, missing surveys and any corrections based on later years. Separately record the public release date and evidence URL for each value you transcribe.

| Check | Evidence to read | Question for the reviewer |
| --- | --- | --- |
| Historical wolf charts | [2001 Fig. 5](https://www.nps.gov/yell/learn/nature/upload/wolfrpt01.pdf#page=12) and [2002 Fig. 6](https://www.nps.gov/yell/learn/nature/upload/wolfrpt02.pdf#page=12) | Compare the labelled bars with the accompanying regional totals and later chart. Which years change? |
| 1996 wolves | [1997 report, pp. 8 and 19](https://www.nps.gov/yell/learn/nature/upload/wolf97.pdf#page=8) | Which column is retrospective? Does the 1997 pack grouping apply to 1996? |
| 2000–01 wolves | [2000 pack table](https://www.nps.gov/yell/learn/nature/upload/Wolfrpt00.pdf#page=8) and [2001 report, pp. 8 and 12](https://www.nps.gov/yell/learn/nature/upload/wolfrpt01.pdf#page=8) | Which packs and solitary wolves did each regional estimate include? |
| 2008 wolves | [December table](https://www.nps.gov/yell/learn/nature/upload/wolf-ar-2008.pdf#page=9) and [early-winter chart](https://www.nps.gov/yell/learn/nature/upload/2014-wolf-report.pdf#page=2) | Do the two estimates refer to the same date and population? |
| 2014 wolves | [Pack accounts, pp. 5–6](https://www.nps.gov/yell/learn/nature/upload/2014-wolf-report.pdf#page=5) | Is there independent evidence assigning the remaining adults to the Northern Range? |
| Missing elk surveys | [Lemke Table 1](https://arc.lib.montana.edu/ojs/index.php/IJS/article/download/3031/2674#page=4) and [Tallian Appendix S1](https://qanr.usu.edu/wild/labs/macnulty-lab/files/tallian-et-al-2017-functional-ecology.pdf#page=13) | Which winters lack total counts? Which estimates use later observations? |
| 1999 elk | [Agency report](https://npshistory.com/publications/yell/ycr/annual-reports/1999.pdf#page=60) and [Tallian Table S1](https://qanr.usu.edu/wild/labs/macnulty-lab/files/tallian-et-al-2017-functional-ecology.pdf#page=17) | Transcribe both flight dates and sector totals. Can the sources agree on the herd total but disagree on the park share? |
| 2019 elk | [Working group report](https://bloximages.chicago2.vip.townnews.com/helenair.com/content/tncms/assets/v3/editorial/2/42/242aa89c-d731-5ca3-aab4-ba9f4d9334a7/5ca685e1acd0e.pdf.pdf#page=1) | Reconstruct observed and classified totals separately. Which release can be dated? |
| 2020–21 elk | [NPS research archive](https://www.nps.gov/yell/learn/science-publications-reports.htm) | Can a survey record be located for each winter? Distinguish absent documentation from a confirmed cancellation. |
| Winter 2022–23 elk | [NPS p. 12](https://www.nps.gov/yell/learn/nature/upload/2023-Wolf-Report-final_web.pdf#page=12) and [Montana district 313](https://fwp.mt.gov/binaries/content/assets/fwp/conservation/elk/2023-montana-elk-counts.pdf#page=2) | Sum the sectors independently. Which number is corroborated? Keep helicopter and fixed-wing results separate. |

## Second pass · compare and record a decision

- [ ] Compare with the [ledger](../data/audit.csv), [pack components](../data/wolf_packs.csv), [sector counts](../data/elk_sectors.csv) and [flight windows](../reports/survey_calendar.csv). Log each discrepancy, including unresolved differences.
- [ ] Trace the exact [Table 2](https://doi.org/10.1002/wlb3.01358) values used for modelling. Verify what was known at each cutoff using the [training](../reports/training_availability.csv) and [forecast](../reports/availability.csv) reports. Matching counts alone do not establish equivalent methods.
- [ ] For each row, enter the verified public release date (`release_date`, YYYY-MM-DD) and evidence URL (`release_source`) for the exact `mech_table2` value. A survey date or a report about a comparator does not establish release. If unverified, record `unknown` and leave the URL blank.
- [ ] Record `forecast_eligible` and the reason for each row. Use `yes` only after verifying release by the cutoff, geographic scope, processing and independence from later observations. Use `no` for confirmed exclusions and `pending` for unresolved cases. Exclude pending rows from forecasts.
- [ ] Agree the forecast date and winter convention before refitting. The proposed date is 31 December of the preceding calendar year.
- [ ] Record reviewer, date, evidence URL and page, independently transcribed value, decision and rationale in the PR review. Keep disputed inputs pending. Update the ledger only when the supporting evidence is available.
- [ ] Run the [reproduction checks](METHODS.md) after any data change. Have another researcher inspect the resulting diff.

A passing CI run verifies consistency. It cannot provide the independent scientific sign-off required by issue #1.
