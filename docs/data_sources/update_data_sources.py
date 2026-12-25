"""Generate data_sources.md from the source inventory."""

import csv
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
SECTIONS = [
    ("cases", "Cases"),
    ("deaths", "Deaths"),
    ("hosp_occupancy", "Hospital occupancy"),
    ("icu_occupancy", "ICU occupancy"),
    ("hosp_admissions", "Hospital admissions"),
    ("icu_admissions", "ICU admissions"),
    ("tests_completed", "Tests completed"),
    ("vaccine_coverage", "Vaccine coverage"),
    ("vaccine_administration", "Vaccine administration"),
    ("vaccine_distribution", "Vaccine distribution"),
]


def source_entry(row):
    if row["not_available"]:
        source = "Not available"
    else:
        source = f"{row['source_name']} ({row['date_begin']}–{row['date_end']})"
    if row["value_name"] in ("cases", "deaths") and row["pt_replacement"]:
        source = "Province-level data: " + source
    return "- " + source


def gen_table(rows, metric, title):
    # Sort regions alphabetically, keeping the inventory order within each region.
    sources = defaultdict(list)
    for row in rows:
        if row["value_name"] == metric:
            sources[row["region"]].append(source_entry(row))

    entries = [(region, "<br>".join(sources[region])) for region in sorted(sources)]
    # Preserve the original Markdown padding of two extra spaces for headers.
    header = "Data sources"
    longest = max((len(text) for _, text in entries), default=0)
    width = max(len(header) + 2, longest)
    lines = [
        "<details>",
        f"<summary><b>{title}</b></summary>",
        "",
        f"| P/T   | {header:<{width}} |",
        f"|:------|:{'-' * (width + 1)}|",
    ]
    lines.extend(f"| {region:<5} | {text:<{width}} |" for region, text in entries)
    lines.append("</details>")
    return "\n".join(lines)


def main():
    with (HERE / "data_sources.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    sections = ["## Detailed description of data sources"]
    sections.extend(gen_table(rows, metric, title) for metric, title in SECTIONS)
    (HERE / "data_sources.md").write_text("\n\n".join(sections), encoding="utf-8")


if __name__ == "__main__":
    main()
