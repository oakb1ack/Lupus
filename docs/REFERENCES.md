# Report reference checks

This page records who opened each source in the [report's reference list](REPORT.md#references) and what it says. `tests/test_report_references.py` fails if a source is cited but not listed, listed but not cited, or missing from this table.

| Source | Claim in the report | What the source shows | Checked |
|---|---|---|---|
| [Loveless (2019)](https://bloximages.chicago2.vip.townnews.com/helenair.com/content/tncms/assets/v3/editorial/2/42/242aa89c-d731-5ca3-aab4-ba9f4d9334a7/5ca685e1acd0e.pdf.pdf#page=4) | Yearly elk harvest, 2004 to 2017, for the whole northern herd | Supported. Table 4 gives harvest for "northern Yellowstone elk". All 14 rows match [our copy](../data/harvest.csv). Page 1 names Montana Fish, Wildlife and Parks as the preparer. | 2026-12-30 |
| [Mech (2024)](https://doi.org/10.1002/wlb3.01358) | Yearly elk and wolf counts, credited to the Yellowstone Center for Resources | Supported. rom375 opened the link, confirmed that it works, and supplied the Table 2 caption and rows from the paper. All 29 years match [our copy](../data/northern_range.csv). The publisher blocks automated access, so Claude did not open it. | 2026-12-30 |
| [Menne et al. (2012)](https://doi.org/10.7289/V5D21VHZ) | Daily snow depth at Mammoth, Wyoming | Supported. The DOI opens NOAA's dataset page, which includes snow depth. Rebuilding [our copy](../data/winter.csv) from the live station file, USC00489905, gave the same values for all 28 winters. | 2026-12-30 |
| [National Park Service (2025)](https://www.nps.gov/yell/learn/nature/elk.htm) | The northern herd also uses land outside the park | Supported. The page says most of the herd now migrates out of the park, into national forest and private land. | 2026-12-30 |
| [Smith et al. (2005)](https://www.nps.gov/yell/learn/nature/upload/wolfrpt04.pdf) | About 20% of collared wolves died each year. Kill rates were close to the model's while elk were plentiful | Supported. PDF page 9 gives 20% as the 10-year average. PDF page 18 gives winter rates of 1.8 and 1.1 elk per wolf per 30 days, which we converted to yearly rates on the [methods page](METHODS.md#kill-rates). | 2026-12-30 |
| [White et al. (2024)](https://www.nps.gov/yell/learn/nature/upload/ELK-BOOK-FOR-WEB_accessible.pdf) | Elk growth from 1969 to 1975, the 1994 count, and a kill rate of about 12 elk per wolf per year | Supported on PDF pages 35, 36 and 82. The book cites other studies for these figures, and we have not read those. It prints no publication year, so 2024 comes from the PDF file's own date. | 2026-12-30 |

Claude opened every link except Mech. The Loveless report is a copy hosted for a newspaper, the Helena Independent Record. Replace it if Montana Fish, Wildlife & Parks publishes its own copy.

NOAA also asks users to cite [an article describing the dataset](https://doi.org/10.1175/JTECH-D-11-00103.1). It is not in the reference list because the publisher blocked our attempt to open it. Add it once someone has read it.

## Adding a source

1. Cite it in the report as a link, such as `[Mech (2024)](https://doi.org/10.1002/wlb3.01358)`. Use "et al." for two or more authors.
2. Add it to the report's reference list in alphabetical order, in the same format as the others.
3. Open the link, confirm that it supports the claim, and add a row here with the date.
