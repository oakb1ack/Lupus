<!-- writing: allow long-page -->
# Northern Range data review

These files are staged separately from fitted model inputs. Blanks indicate excluded or unavailable values. Check dates, coverage and publication timing before joining. Follow [the audit](https://github.com/oakb1ack/Lupus/issues/1).

- [Wolves](wolves.csv) transcribes Northern Range totals from NPS year-end tables for [2023 p.4](https://www.nps.gov/yell/learn/nature/upload/2023-Wolf-Report-final_web.pdf#page=4), [2024 p.4](https://www.nps.gov/yell/learn/nature/upload/2024-YELL-Wolf-Cougar-and-Elk-Report.pdf#page=4) and [2025 p.5](https://home.nps.gov/yell/learn/upload/2025-YELL-Wolf-Cougar-Elk-Project-Annual-Report-508.pdf#page=5). Surviving pups in December cannot identify births or annual survival alone. The 2023 total agrees with the existing series.
- [Elk](elk.csv) transcribes [2019 survey Table 5](https://bloximages.chicago2.vip.townnews.com/helenair.com/content/tncms/assets/v3/editorial/2/42/242aa89c-d731-5ca3-aab4-ba9f4d9334a7/5ca685e1acd0e.pdf.pdf#page=5). Late-winter ratios cover Montana and park sectors together. Withhold 1996 pending sector confirmation and 2014 because only the northern sector was surveyed. The ratio describes composition. It cannot identify birth rates. Brow-tined bull harvest is a subset of harvest. Do not add it to totals. Table 4 and Table 5 disagree on this category in 2004–2008, including 123 versus 114 in 2004. Resolve before modelling.
- [Climate](climate.csv) comes from [NOAA Mammoth](https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USC00489905.dly). Run `python3 -m src.climate` from the project root to refresh. December through March labelled by ending year. Exclude missing and quality-flagged values. Daily temperature extrema and snow depth are averaged separately at 90% coverage. Precipitation totals require every day. Trace uses NOAA numeric values. Review accumulation flags and station representativeness before use. [Format](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt).

Dryad indexed [wolf harvest](https://doi.org/10.5061/dryad.x3ffbg7tc) version 300077 and [elk survival](https://doi.org/10.5061/dryad.573n5tbcs) version 247066. File downloads were denied. No estimates were inferred from metadata.

## Wolf demography · issue #3

[Annual age composition](wolf_demography.csv) records Northern Range year-end estimates from [Yellowstone Wolf Project reports](https://www.nps.gov/yell/learn/science-publications-reports.htm) with direct PDF pages. The short [dated series](wolves.csv) provides an overlap check. Group sizes follow each table's row order, including loners where listed. A question mark preserves the unknown Cottonwood group in 2009. The 40 reported wolves are the sum of known rows. The 2014 summary reports 17 surviving northern pups but the regional adult total is unresolved. No subtraction from a different early-winter series was used.

The 2008 table gives 56 wolves against the index of 57. Group composition and territorial assignment can change across years. These data describe surviving pups at year-end, without a consistent denominator for births, deaths or dispersal. They cannot provide pup survival probabilities or harvest mortality rates by themselves.

## Elk telemetry and recruitment · issue #4

[Collared cow elk](elk_telemetry.csv) are monitored individuals. Counts of deaths by cause describe recorded events. Zero means none reported in that category. In 2023 the report describes cows in YNP (pp. 12–13), three beacon failures and a subsequent live resighting. In 2024 the northern herd gained 19 new collars in December and one beacon failed. In 2025 collar deployment was postponed. Denominators change with monitoring. Do not estimate survival by dividing deaths by starting collars.

The [2019 helicopter survey, p.1](https://bloximages.chicago2.vip.townnews.com/helenair.com/content/tncms/assets/v3/editorial/2/42/242aa89c-d731-5ca3-aab4-ba9f4d9334a7/5ca685e1acd0e.pdf.pdf#page=1) covered most of the northern range on 17–19 March. Of 5,800 observed, 5,510 were classified including 629 calves, 214 yearling bulls and 524 mature bulls. The remaining 4,143 cows reproduce the reported 15.2 calves per 100 cows after rounding.

[Dryad methods](https://doi.org/10.5061/dryad.573n5tbcs) describe June–May exposure in 2000–09 and 2011–16. Follow-up can end with death, collar failure or disappearance. Two analysis formats cover the same elk. The [Zenodo companion](https://doi.org/10.5281/zenodo.8180553) supplies analysis scripts. Individual exposure and censoring records are still needed for survival estimation.

## Candidate drivers · issue #6

1. [Wolf kill composition](wolf_kills.csv) provides a direct diet check. These project-wide detections include uncertain attributions and other prey in the denominator. Scavenging is excluded. Survey effort and time spent searching differ. They cannot establish kills per wolf per year. Test whether bison availability improves held-out elk predictions once matching summer bison counts, wolf exposure and regional winter kills are available.
2. [Cougar estimates](https://www.nps.gov/yell/learn/upload/2025-YELL-Wolf-Cougar-Elk-Project-Annual-Report-508.pdf#page=2) combine camera detections and telemetry. The 34–46 range for 2021–24 represents multiple years in the northern study area. Do not repeat a midpoint as four observations.
3. Bear abundance and forage remain unverified. Require seasonal overlap with calf recruitment, northern-range survey effort and detection information for bears, and a consistent spatial mask and cloud coverage for growing-season vegetation. Avoid ecosystem-wide bear totals as local counts.

These records remain outside calibration. See the [seasonal comparison notes](PREY.md) before joining records.

## Harvest seasons · issue #2

[Early records](early_harvest.csv) use the ending year of a two-year season. [Lemke Table 1](https://arc.lib.montana.edu/ojs/index.php/IJS/article/download/3031/2674#page=4) reports fall and winter removals, including some illegal or wounded animals. [Table 32](https://defenders.org/sites/default/files/publications/wolves_and_people_in_yellowstone.pdf#page=56) supplies late harvest alone after 1997. Blank totals are unknown. Its 2003–04 entry of 702 differs from 457 labelled 2004 in the [baseline](harvest.csv). Resolve whether late seasons use licence years or winter endings before joining.

[HD313 estimates](hd313_harvest.csv) are visual readings from the [Montana FWP management plan, printed p. 223](https://fwp.mt.gov/binaries/content/assets/fwp/conservation/elk/elk-management-plan/region-3-elk-plan.pdf#page=28). Bars use the 0 and 400 grid lines as anchors. Round to the nearest ten animals. Small differences within a few animals are below chart resolution. Hunter effort is transcribed from the adjacent table for even licence years only. Antler status does not establish age or sex. The 2017 overlap is a scale check only. Avoid adding approximate categories to the exact totals. Tribal treaty harvest falls outside FWP management authority.

Migrating herd members can cross the park boundary during hunting seasons. District harvest therefore cannot be assigned directly to the park population. Retain these data for review until exact annual district records, survey timing and geographic coverage are reconciled.

## Winter coverage sensitivity · issue #5

Run `python3 -m src.snow_audit` to rebuild [snow coverage and paired differences](snow_comparison.csv) from NOAA. [Station metadata](https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-stations.txt) places [Mammoth](https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USC00489905.dly) at 1,890.7 m, [Tower Falls](https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USC00489025.dly) at 1,912.6 m and [Gardiner](https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USC00243378.dly) at 1,607.8 m. These elevations do not establish historical station continuity.

[NOAA flags](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt) distinguish measured traces (T, retain numeric depth) from missing values presumed zero (P, exclude in this sensitivity check). Reject negative or quality-flagged depths. Compare only SNWD in mm. No multi-day precipitation or snowfall accumulation is treated as snow depth.

December through March winters are labelled by ending year. Require 90% coverage for each mean and separately for matched-day differences. In winter 2006 Mammoth has 85 usable days, Tower 90 and Gardiner 107 after excluding 13 presumed zeros. All fall short of 109 days. Across 1995–2025 Tower has 28 qualifying paired winters with a mean difference of +198.4 mm relative to Mammoth. Gardiner has five, averaging −123.0 mm. Each winter receives equal weight. Coverage and geography differ, so keep the stations separate.

The existing retrospective analysis uses Mammoth winter t for year t+1. Verify publication timing and station changes before applying that lag prospectively. Existing climate files retain their original handling of presumed zeros.

[Archived snow records](snow_records.json) contain 331 monthly fixed-width SNWD rows from [Menne et al., GHCN-Daily, NOAA NCEI](https://doi.org/10.7289/V5D21VHZ), accessed 22 December 2026. Each station includes its source URL and a SHA-256 digest of its selected ASCII rows joined with LF including the final newline. Rows preserve measurement and quality flags. Absent months remain absent. The digest checks the subset rather than the entire upstream file.

Default builds are offline. To refresh, download each listed source under its original station filename into one directory, then run `python3 -m src.snow_audit --refresh-from DIRECTORY --accessed YYYY-MM-DD` with the actual retrieval date. Review changes to flags, coverage and station metadata alongside the regenerated comparison before committing.
