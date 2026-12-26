# New Brunswick COVID-19 deaths

The [main dataset](../../data/pt/deaths_pt.csv) reports deaths in New Brunswick by date of death through August 26, 2023 and by week of death thereafter. This directory contains an alternative series based on public reporting and a separate monthly disclosure.

## Alternative reporting series

- [Provincial time series](nb_deaths_reporting_pt.csv)
- [Health region time series](nb_deaths_reporting_hr.csv)

These files follow the same format as the main dataset. They preserve publicly reported cumulative counts, including retrospective revisions and eight additional weeks of health region reporting.

| Period | Source |
| --- | --- |
| 2020-03-08 to 2021-03-07 | [CCODWG](../../raw_data/ccodwg/can_deaths_hr_ts.csv) |
| 2021-03-08 to 2022-03-29 | [New Brunswick dashboard](../../raw_data/static/nb/nb_deaths_hr_ts.csv) |
| 2022-04-02 to 2022-12-10 | [COVIDWATCH](../../raw_data/reports/nb/nb_weekly_report.csv) |
| 2022-12-17 to 2023-12-30 | [Public Health Agency of Canada](../../raw_data/active_ts/can/can_deaths_pt_ts.csv) |

The series has two notable discontinuities.

- **October 8, 2022.** The historical COVIDWATCH CSV retains the [original week 40 total of 493](https://archive.org/download/cc19da_25a997a0-60b9-45e2-8e1c-3fbfe4ae99e7/cc19da_25a997a0-60b9-45e2-8e1c-3fbfe4ae99e7.zip/weekly-update-full-report_2022-10-12_22-12.pdf). The alternative series uses the [October 14 reissue](https://www2.gnb.ca/content/dam/gnb/Departments/eco-bce/Promo/covid-19/report-rapport/COVIDReport2022-Week40.pdf). The increase from 490 to 572 includes three newly reported deaths and a [retrospective reconciliation](https://archive.org/download/cc19da_extra-datasets/nb/Deceased-Reconciliation.zip/Deceased-Reconciliation.pdf) that added 125 deaths and removed 46.
- **December 17, 2022.** The cumulative count rose from [628](https://www2.gnb.ca/content/dam/gnb/Departments/eco-bce/Promo/covid-19/report-rapport/covid-report-2022-week-49.pdf) to 722. [COVIDWATCH](https://archive.org/download/cc19da_25a997a0-60b9-45e2-8e1c-3fbfe4ae99e7/cc19da_25a997a0-60b9-45e2-8e1c-3fbfe4ae99e7.zip/weekly-update-full-report_2022-12-20_22-20.pdf#page=6) identified eight newly confirmed deaths. The remaining increase of 86 is unexplained.

The alternative series ends with 989 deaths, compared with 988 in the main dataset.

## Access to information request

Jean-Paul R. Soucy obtained [historical mortality data](https://archive.org/download/cc19da_extra-datasets/nb/FOI-ATI-9925.zip) from the New Brunswick Department of Health through access to information request ATI 9925.

- The [health region file](../../raw_data/static/nb/nb_deaths_ati9925_hr_ts.csv) used in the main dataset contains cumulative counts derived from the revised daily disclosure dated December 9, 2026.
- [Monthly provincial deaths](nb_deaths_ati9925_monthly.csv) were transcribed from a separate disclosure.

Both disclosures cover March 1, 2020 to October 15, 2022. The daily and monthly counts total 715 and 716 deaths, respectively. They differ only in September–November 2021.

See the [Archive README](https://archive.org/download/cc19da_extra-datasets/nb/FOI-ATI-9925.zip/README.md) for further details.

## Subsequent deaths in the main dataset

We extracted [daily provincial counts](../../raw_data/static/nb/nb_deaths_covidwatch_pt_ts.csv) from the vector graphics in [Figure 5 of the final COVIDWATCH report](https://www.gnb.ca/content/dam/GNB3/t/ls/hea/covid/covid-report-2023-weeks-30-34.pdf#page=6). The extracted counts match the published seasonal total of 277 deaths. During the 49 days of overlap with the daily disclosure, both sources record 58 deaths and agree on 47 dates. The main series uses the 219 COVIDWATCH deaths from October 16, 2022 to August 26, 2023.

Beginning August 27, 2023, weekly counts from the Public Health Agency of Canada agree with [Respiratory Watch](https://archive.org/download/cc19da_2e985e29-fbf0-4039-99d5-4eb8870862cc/cc19da_2e985e29-fbf0-4039-99d5-4eb8870862cc.zip/RespiratoryReport_2024-01-09_22-18.pdf#page=10). These counts are restricted to confirmed cases who died during a hospital admission.

See the [data notes](../../docs/values/values.json) for changes in mortality definitions and reporting limitations.
