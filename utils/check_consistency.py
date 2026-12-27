"""Run from the CovidTimelineCanada root with python3 utils/check_consistency.py.

Check the main tables and local references without rebuilding the data.
values.json defines the geographic levels. data_sources.csv identifies
available jurisdictions, independent totals and changes of source.
Check changes between consecutive levels. Opening balances and the dates of
historical gaps are not inferred. Stop at the first inconsistency.
"""

import csv
import json
import sys
from collections import defaultdict
from datetime import date
from decimal import Decimal, DecimalException
from pathlib import Path
from uuid import UUID


def check(condition, message):
    if not condition:
        raise ValueError(message)


def rows(path, columns=None):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        header = reader.fieldnames or []
        check(header and len(header) == len(set(header)), f"{path}: bad header")
        if columns:
            check(set(header) == columns, f"{path}: unexpected columns {header}")
        for row in reader:
            where = f"{path}:{reader.line_num}"
            check(None not in row and None not in row.values(), f"{where}: wrong field count")
            yield where, row


def day(text, where):
    try:
        d = date.fromisoformat(text)
        if d.isoformat() == text:
            return d
    except ValueError:
        pass
    raise ValueError(f"{where}: invalid date {text!r}")


def inventory(provinces):
    sources = defaultdict(list)
    seen = set()
    for where, row in rows("docs/data_sources/data_sources.csv"):
        key = tuple(row.values())
        check(key not in seen, f"{where}: duplicate source row")
        seen.add(key)
        check(row["region"] in provinces | {"CAN"}, f"{where}: unknown region")
        for flag in ("not_available", "pt_replacement"):
            check(row[flag] in ("", "1"), f"{where}: invalid {flag}")
        if row["pt_replacement"]:
            check(row["geo"] == "province_territory" and row["region"] in provinces,
                  f"{where}: invalid provincial replacement")
        sources[row["value_name"]].append(row)
        if row["not_available"]:
            continue
        check(row["geo"] in {"health_region", "province_territory", "canada"}, f"{where}: invalid geo")
        for field in ("date_begin", "date_end"):
            row[field] = day(row[field], where)
        check(row["date_begin"] <= row["date_end"], f"{where}: reversed date range")
        for uid in filter(None, row["uuid"].split("; ")):
            try:
                UUID(uid)
            except ValueError:
                raise ValueError(f"{where}: invalid UUID {uid!r}") from None
        fields = set()
        for pattern in row["file"].split("; "):
            files = list(Path("raw_data").glob(pattern)) if pattern else []
            check(files, f"{where}: no input matching {pattern!r}")
            for path in files:
                with path.open(encoding="utf-8-sig", newline="") as f:
                    fields.update(next(csv.reader(f), []))
        missing = set(row["input_field"].split("; ")) - fields - {""}
        check(not missing, f"{where}: missing input fields {sorted(missing)}")
    return sources


def number(text, where):
    if not text:
        return None
    try:
        n = Decimal(text)
        if n.is_finite():
            return n
    except DecimalException:
        pass
    raise ValueError(f"{where}: invalid number {text!r}")


def read_table(path, metric, expected, regions, coverage):
    regional = path.parent.name == "hr"
    columns = {"name", "region", "date", "value", "value_daily"}
    if regional:
        columns.add("sub_region_1")
    series = defaultdict(dict)
    for where, row in rows(path, columns):
        pt, hr = row["region"], row.get("sub_region_1")
        d = day(row["date"], where)
        place = f"{pt}/{hr}" if hr else pt
        where = f"{where} ({place} {d})"
        check(row["name"] == metric and pt in expected, f"{where}: unexpected metric or region")
        if regional:
            check((pt, hr) in regions or hr == "9999", f"{where}: unknown health region")
        values = series[pt, hr]
        check(d not in values, f"{where}: duplicate observation")
        value = number(row["value"], where)
        change = number(row["value_daily"], where)
        if value is not None:
            valid = 0 <= value <= 100 if coverage else value >= 0 and value == value.to_integral_value()
            check(valid, f"{where}: invalid level {value}")
        if values:
            previous = next(reversed(values))
            check((d - previous).days == 1, f"{where}: expected the day after {previous}")
            prior = values[previous]
            delta = None if value is None or prior is None else value - prior
            check(change == delta, f"{where}: value_daily {change}, expected {delta}")
        elif value is None:
            check(change is None, f"{where}: change without a level")
        values[d] = value
    missing = expected - {pt for pt, hr in series}
    check(series and not missing, f"{path}: missing series {sorted(missing)}")
    if regional:
        missing = {(p, h) for p, h in regions if p in expected} - series.keys()
        check(not missing, f"{path}: missing health regions {sorted(missing)}")
    return series


def regional_totals(metric, tables, sources):
    checked = 0
    for (pt, _), levels in tables["pt"].items():
        parts = [v for (p, _), v in tables["hr"].items() if p == pt]
        # Independent totals persist between successive reporting periods.
        replacements = [r for r in sources if r["region"] == pt and r["pt_replacement"]]
        if replacements:
            start = min(r["date_begin"] for r in replacements)
            end = max(r["date_end"] for r in replacements)
        for d, level in levels.items():
            if replacements and start <= d <= end:
                continue
            check(parts and all(v.get(d) is not None for v in parts), f"{metric} {pt} {d}: incomplete HRs")
            total = sum(v[d] for v in parts)
            check(total == level, f"{metric} {pt} {d}: HR sum {total}, PT {level}")
            checked += 1
    return checked


def national_totals(metric, tables, sources, origin):
    canada = tables["can"]["CAN", None]
    national = [r for r in sources if r["region"] == "CAN"]
    report = Path(f"data/can/{metric}_can_completeness.json")
    completeness = {}
    # These three files are part of the published data format. Check any others present too.
    if report.exists() or metric in {"cases", "deaths", "tests_completed"}:
        completeness = json.loads(report.read_text(encoding="utf-8"))
        check(set(completeness) == {d.isoformat() for d in canada}, f"{report}: dates differ from Canada")
    latest, checked = {}, 0
    for d, value in canada.items():
        active = {p: v[d] for (p, _), v in tables["pt"].items() if d in v}
        if completeness:
            item = completeness[d.isoformat()]
            members = [item["pt"]] if isinstance(item["pt"], str) else item["pt"]
            check(item["pt_n"] == len(active) and sorted(members) == sorted(active),
                  f"{report} {d}: expected {sorted(active)}, found {item}")
        # The most recent PT level still contributes after that PT stops reporting.
        latest.update(active)
        roles = {r["geo"] for r in national if r["date_begin"] <= d <= r["date_end"]}
        # Dated national source segments take precedence over the general origin.
        if "canada" in roles or (not roles and origin == "can"):
            continue
        check(latest and None not in latest.values(), f"{metric} {d}: incomplete PT levels")
        total = sum(latest.values())
        check(total == value, f"{metric} {d}: PT sum {total}, Canada {value}")
        checked += 1
    return checked, len(completeness)


def main():
    provinces = {r["region"] for _, r in rows("geo/pt.csv")}
    regions = {(r["region"], r["hruid"]) for _, r in rows("geo/hr.csv")}
    sources = inventory(provinces)
    definitions = json.loads(Path("docs/values/values.json").read_text(encoding="utf-8"))
    files = {}
    for path in Path("data").glob("*/*.csv"):
        level = path.parent.name
        key = path.stem.removesuffix("_" + level), level
        check(key not in files, f"{path}: duplicate metric and geography")
        files[key] = path
    check(files and definitions and provinces and regions, "Empty data or geographic metadata")
    n_files = len(files)
    count = n_series = regional = national = complete = 0
    unused = set(sources)
    for metric, definition in definitions.items():
        family = max((f for f in sources if metric == f or metric.startswith(f + "_")),
                     key=len, default=None)
        check(family, f"{metric}: missing source inventory")
        unused.discard(family)
        entries = sources[family]
        available = [r for r in entries if not r["not_available"]]
        pts = {r["region"] for r in available} - {"CAN"}
        absent = {r["region"] for r in entries if r["not_available"]}
        check((pts | absent) == provinces and pts.isdisjoint(absent),
              f"{family}: inconsistent PT availability")
        geo = definition["geo"]
        tables = {}
        for level, origin in geo.items():
            if origin == "na":
                continue
            check(origin in {"hr", "pt", "can"}, f"{metric}: invalid origin {origin}")
            path = files.pop((metric, level), None)
            check(path, f"Missing {level} CSV for {metric}")
            expected = {"CAN"} if level == "can" else pts
            table = read_table(path, metric, expected, regions, family == "vaccine_coverage")
            tables[level] = table
            n_series += len(table)
            count += sum(len(v) for v in table.values())
        check(tables, f"{metric}: no published geography")
        if geo.get("pt") == "hr":
            regional += regional_totals(metric, tables, available)
        if "can" in tables and "pt" in tables:
            sums, entries_checked = national_totals(metric, tables, available, geo["can"])
            national += sums
            complete += entries_checked
    check(not files and not unused, f"Unmatched data or sources: {sorted(files)} {sorted(unused)}")
    print(f"PASS  {n_files} CSVs, {n_series:,} series, {count:,} observations, "
          f"{sum(map(len, sources.values())):,} source rows")
    print(f"      {regional:,} HR to PT sums, {national:,} PT to Canada sums, "
          f"{complete:,} completeness entries")


if __name__ == "__main__":
    try:
        main()
    except (OSError, csv.Error, DecimalException, ValueError, KeyError, TypeError) as error:
        sys.exit(f"FAIL: {error}")
