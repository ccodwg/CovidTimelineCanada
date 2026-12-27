# CovidTimelineCanada source inventory

`data_sources.csv` describes the sources used to construct the main CovidTimelineCanada datasets through December 31, 2023. Each row describes one source segment for a metric and jurisdiction, or marks that series unavailable. One segment can span multiple files, doses or releases. The same file can supply several rows.

To find an observation, select the metric and jurisdiction, check the geographic role and dates, then open the listed file and read `input_field`. Check `source_notes` for exceptions such as a change of field, a revised report or a reconstructed count. A date inside the interval can have a carried value even when no source reported that day.

## File format

The file is UTF-8 CSV with one header row. Within `uuid`, `file` and `input_field`, a semicolon followed by a space separates list items. Quote cells containing commas, double quotes or line breaks and double any embedded double quotes. Empty cells represent inapplicable, absent or unconfirmed information. Flags use `1` or an empty cell. A blank does not represent a measured zero.

## Columns in file order

| Column | Meaning |
|---|---|
| `value_name` | Metric or metric family. The supported values are `cases`, `deaths`, `hosp_occupancy`, `icu_occupancy`, `hosp_admissions`, `icu_admissions`, `tests_completed`, `vaccine_coverage`, `vaccine_administration` and `vaccine_distribution`. |
| `region` | Two-letter province or territory code from `geo/pt.csv`, or `CAN` for a national contribution. This is the jurisdiction served by the row. A national file can supply one province. |
| `source_name` | Name of the source product, report, compilation or disclosure. A date or figure number can identify a specific edition. |
| `uuid` | Dataset identifier or identifiers in the Canadian COVID-19 Data Archive. Blank when no catalogue product is established. A UUID identifies a product across versions. |
| `source_type` | Form of the source history, as defined below. Blank for unavailable series. |
| `file` | One or more local input paths relative to `raw_data/`. An asterisk matches filenames within a directory. Each matching file contributes to at least part of the row. The path beginning `../extra_data/` reaches a supplementary table used in main assembly. |
| `geo` | Geographic level of the contribution, one of `health_region`, `province_territory` or `canada`. Regional inputs may be summed. A provincial file may contain totals reconstructed from regional observations. |
| `date_begin` | First date of the documented source interval on the Timeline calendar, inclusive, in `YYYY-MM-DD` format. |
| `date_end` | Last date of the interval on the same basis, inclusive. |
| `date_shift` | `1 day forward` adds one calendar day to the local observation date. The inventory boundaries already include this shift. Blank means no such shift. |
| `pt_replacement` | `1` identifies an independent provincial or territorial case or death series used in place of the regional sum. The regional series remains available. Blank otherwise. |
| `not_available` | `1` indicates that the main dataset lacks this jurisdiction’s series. Only `value_name` and `region` accompany the flag. Partial coverage and reporting gaps do not qualify. |
| `input_field` | Exact, case-sensitive measurement column in the local file, before assembly. List shared names once and distinct names in order of use. Exclude dates, geographic keys and selection flags. Blank for unavailable series or an unverified field. |
| `source_notes` | Optional plain text identifying a source version, component, selection rule, reconstruction, boundary exception or uncertainty. Blank when the other columns and shared conventions suffice. |

## Source histories

| `source_type` | Interpretation |
|---|---|
| `ts` | A time series supplied as a history or reconstructed from historical records, including line lists, workbooks and charts. |
| `archive_ts` | A history built from successive observations, such as dashboard snapshots or bulletins. This includes provincial series consistent with sums of regional snapshots when the original acquisition route is uncertain. |
| `report` | Values compiled from reports or releases, including compilations preserved in a fixed local file. |

These categories describe how a history is represented. The class is independent of the local directory and filename. An `archive_ts` row may lack an Archive UUID. Agreement with a snapshot establishes that the values can be reproduced from it. The particular copy used for collection may remain unknown.

## Reading a source segment

### Measurements and dates

- `input_field` names the column a reader can find in the local input. For example, New Brunswick hospital occupancy from January 21, 2022 uses local `value` from the publisher’s `HospForC19`. Nova Scotia weekly deaths use `deaths; cumulative_deaths`. The note identifies when the selection changes.
- `value` may hold a cumulative count, an occupancy level or a percentage. Local `value_daily` may hold a whole week’s increment. Assembly can add increments to an earlier balance, take differences between cumulative counts or sum regional levels. For occupancy, differencing gives the net change in occupied beds.
- Dates bound the source’s role. The first reporting period can start earlier than `date_begin`, and a source switch can precede the first eligible observation. In compiled files, read `date_start` and `date_end` alongside `date`, `source` and `notes` where present. The recorded date may differ from the issue date. A later report can revise an earlier period.
- Daily completion can carry the last level forward and fill leading gaps with zeros. A zero change can also follow an explicit zero, an inferred zero or a missing report. Initial hospital and ICU admission balances in Manitoba, New Brunswick and the Northwest Territories have no first daily change because the opening counts were already positive.
- The frozen Public Health Agency of Canada (PHAC) daily case and death files include leading zeros. For histories beginning March 11, 2020, the inventory uses the jurisdiction’s first date in the PHAC comparison file. In Saskatchewan reports with repeated periods, the last eligible nonblank entry in file order supplies the count for each period and geography. Occupancy uses its own observation date.

### Geography and substitutions

For cases and deaths, provincial and territorial totals generally sum health region counts, including Unknown (`9999`). When regional reporting stops, a provincial increment or the difference between a provincial total and the last named-region sum can enter Unknown. Named regions then retain their last counts. A `pt_replacement` row instead supplies the total independently and feeds the Canadian aggregate. Overlap with regional rows is intentional. For historical boundaries and aliases, consult `geo/hr.csv` and `geo/README.md`.

Early COVID-19 Canada Open Data Working Group (CCODWG) regional case and death inputs exclude Unknown except for Alberta deaths. Quebec combines `Inconnu` and `Hors Québec` under Unknown. Look for `CAN` rows to identify independent national sources or a change in how the national series is built. For example, early vaccine distribution sums provincial and territorial allocations before switching to the PHAC Canada row.

### Vaccines

Coverage uses PHAC percentages for doses 1–4, including a separate national series. Administration groups doses 1, 2, 3, 4 and 5+. A grouped date range covers the family, so individual doses can start later. A `dose_*` pattern selects dose files. Earlier Manitoba and Ontario patterns cover three and two doses respectively. Administration totals sum available dose counts on the dose 1 calendar unless a separate total is identified.

Administration uses Saturdays through January 22, 2022 and Sundays from January 30, 2022. In Alberta, New Brunswick and Prince Edward Island, the December 19, 2020 first dose comes from the early CCODWG administration total. PHAC contributes a processed second-dose zero that day and supplies dose 1 from December 26. The PHAC inputs for doses 3, 4 and 5+ begin April 10, 2021 or at the jurisdiction’s later switch to PHAC. A processed zero alone does not establish that a dose was reported.

## Finding the source evidence

1. **Local inputs.** Read the relevant measurement and the row-level citations together. A shared citation can support only some measures. In Prince Edward Island’s compiled reports, a source may be an archived webpage filename. For the precise selection and aggregation rules, consult `Covid19CanadaETL/R/assemble_final_datasets.R` and its helpers.
2. **Archive products.** Look up each UUID in `Covid19CanadaArchive/datasets.json`. For captures, consult `Covid19CanadaArchive-index/uuid/csv/<uuid>.csv` and compare the filename, timestamp, digest and relevant contents. Lists of files and UUIDs describe the segment jointly. Their positions alone do not establish a pairing. Several captures can reproduce the same values.
3. **Shared sources.** British Columbia’s retrospective Situation Report exports for cases, deaths, admissions and testing were recorded April 13, 2024. See `utils/report_bc.R`. Manitoba’s combined surveillance report for the week ending November 12, 2022 is a PDF, followed by HTML reports. COVID-19 Tracker Canada is an intermediary. Individual upstream references are incomplete for its occupancy histories and Manitoba’s bulletin series.
4. **Further detail.** Consult the file’s Git history, `utils/`, `extra_data/README.md` and linked documentation for reconstructions, disclosures and alternative versions. An Archive extra-datasets path can identify a disclosure without a catalogue UUID. Metric definitions, reporting limitations and epidemiological qualifications belong in `docs/values/values.json`. The inventory includes supplementary material only where it contributes to the main series.
