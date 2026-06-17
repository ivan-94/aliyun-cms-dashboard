#!/usr/bin/env python3
"""Validate the supported SLS dashboard JSON subset."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


ALLOWED_DASHBOARD_KEYS = {"dashboardName", "displayName", "description", "attribute", "charts"}
ALLOWED_CHART_KEYS = {"action", "display", "search", "title", "type"}
ALLOWED_CHART_TYPES = {"row", "statpro", "linepro", "tablepro"}
ALLOWED_DISPLAY_KEYS = {
    "displayName",
    "fieldConfig",
    "height",
    "options",
    "panels",
    "width",
    "xPos",
    "yPos",
}
ALLOWED_SEARCH_KEYS = {"chartQueries", "end", "logstore", "query", "start", "topic"}
ALLOWED_QUERY_KEYS = {
    "clusterId",
    "datasource",
    "expr",
    "format",
    "instant",
    "legendFormat",
    "range",
    "refId",
    "regionId",
}
ALLOWED_FORMATS = {"table", "time_series"}
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*[A-Za-z0-9]$")


class Validation:
    def __init__(self) -> None:
        self.errors: list[str] = []

    def add(self, path: str, message: str) -> None:
        self.errors.append(f"{path}: {message}")

    def require_keys(self, obj: dict[str, Any], keys: set[str], path: str) -> None:
        for key in sorted(keys - obj.keys()):
            self.add(path, f"missing required key {key!r}")

    def allow_only_keys(self, obj: dict[str, Any], keys: set[str], path: str) -> None:
        for key in sorted(obj.keys() - keys):
            self.add(path, f"unknown key {key!r}")


def is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_id(value: Any, path: str, state: Validation, *, max_len: int) -> None:
    if not isinstance(value, str):
        state.add(path, "must be a string")
        return
    if not (2 <= len(value) <= max_len):
        state.add(path, f"length must be in [2, {max_len}]")
    if not ID_RE.match(value):
        state.add(path, "must contain only letters, digits, hyphen, or underscore, and start/end with alnum")


def validate_dashboard(data: Any, state: Validation) -> None:
    if not isinstance(data, dict):
        state.add("$", "must be an object")
        return

    state.require_keys(data, {"dashboardName", "displayName", "charts"}, "$")
    state.allow_only_keys(data, ALLOWED_DASHBOARD_KEYS, "$")

    if "dashboardName" in data:
        validate_id(data["dashboardName"], "$.dashboardName", state, max_len=128)
    if "displayName" in data and not isinstance(data["displayName"], str):
        state.add("$.displayName", "must be a string")
    if "description" in data and not isinstance(data["description"], str):
        state.add("$.description", "must be a string")

    attribute = data.get("attribute", {})
    if attribute is not None:
        if not isinstance(attribute, dict):
            state.add("$.attribute", "must be an object")
        else:
            for key, value in attribute.items():
                if not isinstance(key, str):
                    state.add("$.attribute", "keys must be strings")
                if not isinstance(value, str):
                    state.add(f"$.attribute.{key}", "values must be strings")

    charts = data.get("charts")
    if not isinstance(charts, list) or not charts:
        state.add("$.charts", "must be a non-empty array")
        return

    seen_titles: set[str] = set()
    occupied: dict[tuple[int, int], str] = {}
    for index, chart in enumerate(charts):
        validate_chart(chart, f"$.charts[{index}]", state, seen_titles, occupied)


def validate_chart(
    chart: Any,
    path: str,
    state: Validation,
    seen_titles: set[str],
    occupied: dict[tuple[int, int], str],
) -> None:
    if not isinstance(chart, dict):
        state.add(path, "must be an object")
        return

    state.require_keys(chart, {"action", "display", "search", "title", "type"}, path)
    state.allow_only_keys(chart, ALLOWED_CHART_KEYS, path)

    title = chart.get("title")
    if title in seen_titles:
        state.add(f"{path}.title", f"duplicate chart title {title!r}")
    if isinstance(title, str):
        seen_titles.add(title)
    validate_id(title, f"{path}.title", state, max_len=64)

    chart_type = chart.get("type")
    if chart_type not in ALLOWED_CHART_TYPES:
        state.add(f"{path}.type", f"must be one of {sorted(ALLOWED_CHART_TYPES)}")

    if not isinstance(chart.get("action"), dict):
        state.add(f"{path}.action", "must be an object")

    display = chart.get("display")
    if validate_display(display, f"{path}.display", state):
        mark_grid(display, title or path, f"{path}.display", state, occupied)

    validate_search(chart.get("search"), chart_type, f"{path}.search", state)


def validate_display(display: Any, path: str, state: Validation) -> bool:
    if not isinstance(display, dict):
        state.add(path, "must be an object")
        return False

    state.require_keys(display, {"height", "options", "width", "xPos", "yPos"}, path)
    state.allow_only_keys(display, ALLOWED_DISPLAY_KEYS, path)

    for key in ("height", "width", "xPos", "yPos"):
        if key in display and not is_int(display[key]):
            state.add(f"{path}.{key}", "must be an integer")

    width = display.get("width")
    height = display.get("height")
    x_pos = display.get("xPos")
    y_pos = display.get("yPos")
    if is_int(width) and not 1 <= width <= 24:
        state.add(f"{path}.width", "must be in [1, 24]")
    if is_int(height) and height < 1:
        state.add(f"{path}.height", "must be >= 1")
    if is_int(x_pos) and not 0 <= x_pos <= 23:
        state.add(f"{path}.xPos", "must be in [0, 23]")
    if is_int(y_pos) and y_pos < 0:
        state.add(f"{path}.yPos", "must be >= 0")
    if is_int(width) and is_int(x_pos) and x_pos + width > 24:
        state.add(path, "xPos + width must not exceed 24")

    if "displayName" in display and not isinstance(display["displayName"], str):
        state.add(f"{path}.displayName", "must be a string")
    if "fieldConfig" in display and not isinstance(display["fieldConfig"], dict):
        state.add(f"{path}.fieldConfig", "must be an object")
    if "options" in display and not isinstance(display["options"], dict):
        state.add(f"{path}.options", "must be an object")
    if "panels" in display and not isinstance(display["panels"], list):
        state.add(f"{path}.panels", "must be an array")

    return all(is_int(display.get(key)) for key in ("height", "width", "xPos", "yPos"))


def mark_grid(
    display: dict[str, Any],
    title: str,
    path: str,
    state: Validation,
    occupied: dict[tuple[int, int], str],
) -> None:
    x_pos = display["xPos"]
    y_pos = display["yPos"]
    width = display["width"]
    height = display["height"]
    for y in range(y_pos, y_pos + height):
        for x in range(x_pos, x_pos + width):
            cell = (x, y)
            if cell in occupied:
                state.add(path, f"grid overlaps {occupied[cell]!r} at x={x}, y={y}")
                return
            occupied[cell] = title


def validate_search(search: Any, chart_type: Any, path: str, state: Validation) -> None:
    if not isinstance(search, dict):
        state.add(path, "must be an object")
        return

    state.require_keys(search, {"chartQueries", "end", "logstore", "query", "start", "topic"}, path)
    state.allow_only_keys(search, ALLOWED_SEARCH_KEYS, path)

    for key in ("end", "logstore", "query", "start", "topic"):
        if key in search and not isinstance(search[key], str):
            state.add(f"{path}.{key}", "must be a string")

    chart_queries = search.get("chartQueries")
    if not isinstance(chart_queries, list):
        state.add(f"{path}.chartQueries", "must be an array")
        return

    if chart_type == "row" and chart_queries:
        state.add(f"{path}.chartQueries", "row charts must not contain queries")
    if chart_type in {"statpro", "linepro", "tablepro"} and not chart_queries:
        state.add(f"{path}.chartQueries", f"{chart_type} charts must contain at least one query")

    for index, query in enumerate(chart_queries):
        validate_query(query, f"{path}.chartQueries[{index}]", state)


def validate_query(query: Any, path: str, state: Validation) -> None:
    if not isinstance(query, dict):
        state.add(path, "must be an object")
        return

    state.require_keys(query, {"clusterId", "datasource", "expr", "refId", "regionId"}, path)
    state.allow_only_keys(query, ALLOWED_QUERY_KEYS, path)

    for key in ("clusterId", "expr", "refId", "regionId"):
        if key in query and (not isinstance(query[key], str) or not query[key]):
            state.add(f"{path}.{key}", "must be a non-empty string")
    if "format" in query and query["format"] not in ALLOWED_FORMATS:
        state.add(f"{path}.format", f"must be one of {sorted(ALLOWED_FORMATS)}")
    for key in ("instant", "range"):
        if key in query and not isinstance(query[key], bool):
            state.add(f"{path}.{key}", "must be a boolean")
    if "legendFormat" in query and not isinstance(query["legendFormat"], str):
        state.add(f"{path}.legendFormat", "must be a string")

    datasource = query.get("datasource")
    if not isinstance(datasource, dict):
        state.add(f"{path}.datasource", "must be an object")
        return
    for key in sorted(datasource.keys() - {"type", "uid"}):
        state.add(f"{path}.datasource", f"unknown key {key!r}")
    if datasource.get("type") != "prometheus":
        state.add(f"{path}.datasource.type", "must be 'prometheus'")
    if not isinstance(datasource.get("uid"), str) or not datasource.get("uid"):
        state.add(f"{path}.datasource.uid", "must be a non-empty string")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("dashboard_json", type=Path)
    args = parser.parse_args()

    with args.dashboard_json.open() as file:
        data = json.load(file)

    state = Validation()
    validate_dashboard(data, state)

    if state.errors:
        for error in state.errors:
            print(error, file=sys.stderr)
        return 1

    print(f"OK: {args.dashboard_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
