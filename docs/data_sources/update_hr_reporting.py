"""Generate hr_reporting.md from the case and death source histories."""

import csv
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
SINGLE_HR = {"NT", "NU", "PE", "YT"}
MULTIPLE_HR = {"AB", "BC", "MB", "NB", "NL", "NS", "ON", "QC", "SK"}


def reporting_status(region, history):
    # The last nonempty geography in inventory order determines the reporting level.
    latest_geo = next((row["geo"] for row in reversed(history) if row["geo"]), "")
    if region in SINGLE_HR:
        # PE continued reporting through the end of the PHAC weekly series.
        if latest_geo == "province_territory" and region != "PE":
            end = max(row["date_end"] for row in history)
            if end and end != "present":
                return "Ended reporting completely", end
        return "Still reporting (single HR)", ""

    if latest_geo == "province_territory":
        regional_dates = (
            row["date_end"] for row in history if row["geo"] == "health_region"
        )
        end = max(regional_dates, default="")
        if end:
            return "Ended reporting at HR level", end
    return "Still reporting at HR level", ""


def gen_table(rows, metric):
    histories = defaultdict(list)
    for row in rows:
        if row["value_name"] == metric and not row["pt_replacement"]:
            histories[row["region"]].append(row)

    # The fixed status labels and ISO dates fit the original header widths.
    lines = [
        f"### {metric.capitalize()}",
        "",
        "| P/T   | HR-level reporting status   | Date reporting ended   |",
        "|:------|:----------------------------|:-----------------------|",
    ]
    for region in sorted(SINGLE_HR | MULTIPLE_HR):
        status, end = reporting_status(region, histories[region])
        lines.append(f"| {region:<5} | {status:<27} | {end:<22} |")
    return "\n".join(lines)


def main():
    with (HERE / "data_sources.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    sections = ["## Health region-level data reporting"]
    sections.extend(gen_table(rows, metric) for metric in ("cases", "deaths"))
    (HERE / "hr_reporting.md").write_text("\n\n".join(sections), encoding="utf-8")


if __name__ == "__main__":
    main()
