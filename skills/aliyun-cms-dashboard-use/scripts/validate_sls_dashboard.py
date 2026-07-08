#!/usr/bin/env python3
"""Lint common SLS dashboard JSON shapes used by this skill suite.

This is not an official Alibaba Cloud SLS Dashboard schema. It intentionally
checks a practical subset and reports unknown-but-plausible fields as warnings
instead of treating them as proof that a dashboard is invalid.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


REGISTRY_PATH = Path(__file__).resolve().parents[1] / "references" / "chart-shape-registry.json"


def load_chart_shape_registry() -> dict[str, Any]:
    with REGISTRY_PATH.open(encoding="utf-8") as file:
        return json.load(file)


CHART_SHAPE_REGISTRY = load_chart_shape_registry()
KNOWN_DASHBOARD_KEYS = {"dashboardName", "displayName", "description", "attribute", "charts"}
REQUIRED_CHART_KEYS = {"display", "search", "title", "type"}
KNOWN_CHART_KEYS = REQUIRED_CHART_KEYS | {"action"}
OBSERVED_CHART_TYPES = {"row": "row section"}
OBSERVED_CHART_TYPES.update(
    {chart["apiType"]: chart["chartRef"] for chart in CHART_SHAPE_REGISTRY.get("charts", [])}
)
QUERY_REQUIRED_CHART_TYPES = set(OBSERVED_CHART_TYPES) - {"row"}
COMMON_DISPLAY_KEYS = {
    "height",
    "width",
    "xPos",
    "yPos",
}
for chart in CHART_SHAPE_REGISTRY.get("charts", []):
    COMMON_DISPLAY_KEYS.update(chart.get("displayKeys", []))
COMMON_SEARCH_KEYS = {
    "chartQueries",
    "dataSourceType",
    "end",
    "interval",
    "isInheritFilter",
    "logstore",
    "query",
    "start",
    "timeSpanType",
    "topic",
    "transformations",
}
COMMON_QUERY_KEYS = {
    "cacheDurationSeconds",
    "clusterId",
    "dataSourceType",
    "datasource",
    "displayName",
    "editorMode",
    "exemplar",
    "expr",
    "fields",
    "format",
    "hide",
    "instant",
    "interval",
    "legendFormat",
    "logstore",
    "method",
    "name",
    "project",
    "query",
    "queryParams",
    "queryType",
    "range",
    "refId",
    "regionId",
    "tokenQuery",
    "type",
    "urlPath",
}
ALLOWED_FORMATS = {"table", "time_series"}
SLS_DATASOURCE_TYPES = {"metricstore", "logstore"}
BUILTIN_DATASOURCE_TYPES = {"builtin"}
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*[A-Za-z0-9]$")
CHART_TITLE_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*[a-z0-9]$")


class Validation:
    def __init__(self, *, mode: str) -> None:
        self.mode = mode
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def add(self, path: str, message: str) -> None:
        self.errors.append(f"{path}: {message}")

    def warn(self, path: str, message: str) -> None:
        self.warnings.append(f"{path}: {message}")

    def require_keys(self, obj: dict[str, Any], keys: set[str], path: str) -> None:
        for key in sorted(keys - obj.keys()):
            self.add(path, f"missing required key {key!r}")

    def warn_unknown_keys(self, obj: dict[str, Any], keys: set[str], path: str) -> None:
        for key in sorted(obj.keys() - keys):
            self.warn(path, f"unknown key {key!r}")


def is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_id(value: Any, path: str, state: Validation, *, max_len: int, strict: bool = True) -> None:
    report = state.add if strict else state.warn
    if not isinstance(value, str):
        report(path, "must be a string")
        return
    if not (2 <= len(value) <= max_len):
        report(path, f"length must be in [2, {max_len}]")
    if not ID_RE.match(value):
        report(path, "should contain only letters, digits, hyphen, or underscore, and start/end with alnum")


def is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_chart_title(value: str, path: str, state: Validation) -> None:
    if not (2 <= len(value) <= 64):
        state.add(path, "length must be in [2, 64]")
    if not CHART_TITLE_RE.match(value):
        state.add(
            path,
            "must contain only lowercase letters, digits, hyphen, or underscore, and start/end with alnum",
        )


def is_string_or_number(value: Any) -> bool:
    return isinstance(value, (int, float, str)) and not isinstance(value, bool)


def looks_like_chart_fragment(data: dict[str, Any]) -> bool:
    return "charts" not in data and REQUIRED_CHART_KEYS.issubset(data.keys())


def validate_dashboard(data: Any, state: Validation) -> None:
    if not isinstance(data, dict):
        state.add("$", "must be an object")
        return

    if looks_like_chart_fragment(data):
        state.warn("$", "input looks like a single chart fragment; validating chart shape only")
        validate_chart(data, "$", state, set(), {})
        return

    state.require_keys(data, {"dashboardName", "displayName", "charts"}, "$")
    state.warn_unknown_keys(data, KNOWN_DASHBOARD_KEYS, "$")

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

    state.require_keys(chart, REQUIRED_CHART_KEYS, path)
    state.warn_unknown_keys(chart, KNOWN_CHART_KEYS, path)

    title = chart.get("title")
    if title in seen_titles:
        state.add(f"{path}.title", f"duplicate chart title {title!r}")
    if isinstance(title, str):
        seen_titles.add(title)
    if not is_non_empty_string(title):
        state.add(f"{path}.title", "must be a non-empty string")
    else:
        validate_chart_title(title, f"{path}.title", state)

    chart_type = chart.get("type")
    if not isinstance(chart_type, str):
        state.add(f"{path}.type", f"must be one of observed types {sorted(OBSERVED_CHART_TYPES)}")
    elif chart_type not in OBSERVED_CHART_TYPES:
        message = (
            f"unsupported or unobserved chart type {chart_type!r}; observed types are "
            f"{sorted(OBSERVED_CHART_TYPES)}. Do not generate this type until a GetDashboard "
            "read-back confirms the API type and references/chart-shape-registry.json lists it"
        )
        if state.mode == "readback":
            state.warn(f"{path}.type", message)
        else:
            state.add(f"{path}.type", f"{message}; use --mode readback for exploratory read-back linting")

    if "action" in chart and not isinstance(chart.get("action"), dict):
        state.add(f"{path}.action", "must be an object")

    display = chart.get("display")
    if validate_display(display, f"{path}.display", state):
        mark_grid(display, title or path, f"{path}.display", state, occupied)

    validate_search(chart.get("search"), chart_type, f"{path}.search", state)


def validate_display(display: Any, path: str, state: Validation) -> bool:
    if not isinstance(display, dict):
        state.add(path, "must be an object")
        return False

    state.require_keys(display, {"height", "width", "xPos", "yPos"}, path)
    state.warn_unknown_keys(display, COMMON_DISPLAY_KEYS, path)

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

    state.require_keys(search, {"chartQueries"}, path)
    state.warn_unknown_keys(search, COMMON_SEARCH_KEYS, path)

    for key in ("dataSourceType", "interval", "logstore", "query", "timeSpanType", "topic"):
        if key in search and not isinstance(search[key], str):
            state.add(f"{path}.{key}", "must be a string")
    for key in ("end", "start"):
        if key in search and not is_string_or_number(search[key]):
            state.add(f"{path}.{key}", "must be a string or number")
    if "isInheritFilter" in search and not isinstance(search["isInheritFilter"], bool):
        state.add(f"{path}.isInheritFilter", "must be a boolean")
    if "transformations" in search and not isinstance(search["transformations"], list):
        state.add(f"{path}.transformations", "must be an array")

    chart_queries = search.get("chartQueries")
    if not isinstance(chart_queries, list):
        state.add(f"{path}.chartQueries", "must be an array")
        return

    if chart_type == "row" and chart_queries:
        state.add(f"{path}.chartQueries", "row charts must not contain queries")
    if isinstance(chart_type, str) and chart_type in QUERY_REQUIRED_CHART_TYPES and not chart_queries:
        state.add(f"{path}.chartQueries", f"{chart_type} charts must contain at least one query")

    for index, query in enumerate(chart_queries):
        validate_query(query, f"{path}.chartQueries[{index}]", state)


def validate_query(query: Any, path: str, state: Validation) -> None:
    if not isinstance(query, dict):
        state.add(path, "must be an object")
        return

    state.require_keys(query, {"datasource"}, path)
    if not any(is_non_empty_string(query.get(key)) for key in ("refId", "name")):
        state.add(path, "must include a non-empty refId or name")
    state.warn_unknown_keys(query, COMMON_QUERY_KEYS, path)

    for key in (
        "clusterId",
        "dataSourceType",
        "displayName",
        "editorMode",
        "expr",
        "format",
        "interval",
        "legendFormat",
        "logstore",
        "method",
        "name",
        "project",
        "query",
        "queryParams",
        "queryType",
        "refId",
        "regionId",
        "tokenQuery",
        "type",
        "urlPath",
    ):
        if key in query and not isinstance(query[key], str):
            state.add(f"{path}.{key}", "must be a string")
    if "refId" in query and not is_non_empty_string(query["refId"]):
        state.add(f"{path}.refId", "must be a non-empty string")
    if "format" in query and query["format"] and query["format"] not in ALLOWED_FORMATS:
        state.add(f"{path}.format", f"must be one of {sorted(ALLOWED_FORMATS)}")
    for key in ("exemplar", "hide", "instant", "range"):
        if key in query and not isinstance(query[key], bool):
            state.add(f"{path}.{key}", "must be a boolean")
    if "cacheDurationSeconds" in query and not is_int(query["cacheDurationSeconds"]):
        state.add(f"{path}.cacheDurationSeconds", "must be an integer")
    if "fields" in query and not isinstance(query["fields"], list):
        state.add(f"{path}.fields", "must be an array")

    datasource = query.get("datasource")
    datasource_type = validate_datasource(datasource, f"{path}.datasource", state)
    if not datasource_type:
        return

    if datasource_type == "prometheus":
        validate_prometheus_query(query, path, state)
    elif datasource_type in BUILTIN_DATASOURCE_TYPES:
        validate_builtin_query(query, path, state)
    elif datasource_type in SLS_DATASOURCE_TYPES:
        validate_sls_query(query, datasource_type, path, state)
    else:
        state.add(
            f"{path}.datasource.type",
            (
                f"unsupported datasource type {datasource_type!r}; expected prometheus, "
                "metricstore, logstore, or builtin"
            ),
        )


def validate_datasource(datasource: Any, path: str, state: Validation) -> str | None:
    if isinstance(datasource, str):
        if not datasource:
            state.add(path, "must be a non-empty string or object")
            return None
        return datasource

    if not isinstance(datasource, dict):
        state.add(path, "must be a string or object")
        return None

    state.warn_unknown_keys(datasource, {"subType", "type", "uid"}, path)
    datasource_type = datasource.get("type")
    if not is_non_empty_string(datasource_type):
        state.add(f"{path}.type", "must be a non-empty string")
        return None
    if "uid" in datasource and not is_non_empty_string(datasource["uid"]):
        state.add(f"{path}.uid", "must be a non-empty string")
    return datasource_type


def validate_prometheus_query(query: dict[str, Any], path: str, state: Validation) -> None:
    state.require_keys(query, {"clusterId", "expr", "regionId"}, path)
    for key in ("clusterId", "expr", "regionId"):
        if key in query and not is_non_empty_string(query[key]):
            state.add(f"{path}.{key}", "must be a non-empty string")

    datasource = query.get("datasource")
    if not isinstance(datasource, dict) or not is_non_empty_string(datasource.get("uid")):
        state.add(f"{path}.datasource.uid", "must be a non-empty string for prometheus queries")


def validate_builtin_query(query: dict[str, Any], path: str, state: Validation) -> None:
    for key in ("name", "type"):
        if not is_non_empty_string(query.get(key)):
            state.add(f"{path}.{key}", "must be a non-empty string for builtin sample queries")


def validate_sls_query(query: dict[str, Any], datasource_type: str, path: str, state: Validation) -> None:
    if is_console_placeholder_sls_query(query, datasource_type):
        state.warn(
            path,
            (
                "looks like a console placeholder SLS query; it is accepted by Dashboard API "
                "but should be replaced with project/logstore/query when the panel must show real data"
            ),
        )
        return

    for key in ("project", "logstore"):
        if not is_non_empty_string(query.get(key)):
            state.add(f"{path}.{key}", f"must be a non-empty string for {datasource_type} queries")

    has_query_text = any(is_non_empty_string(query.get(key)) for key in ("query", "tokenQuery", "expr"))
    if not has_query_text:
        state.add(f"{path}.query", f"{datasource_type} queries must include query, tokenQuery, or expr")


def is_console_placeholder_sls_query(query: dict[str, Any], datasource_type: str) -> bool:
    return (
        datasource_type == "logstore"
        and is_non_empty_string(query.get("name"))
        and "project" not in query
        and "logstore" not in query
        and "refId" not in query
        and not any(is_non_empty_string(query.get(key)) for key in ("query", "tokenQuery", "expr"))
    )

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        choices=("generated", "readback"),
        default="generated",
        help=(
            "generated blocks unobserved chart types for write paths; readback warns on "
            "unknown chart types while inspecting existing cloud dashboard JSON"
        ),
    )
    parser.add_argument("dashboard_json", type=Path)
    args = parser.parse_args()

    with args.dashboard_json.open() as file:
        data = json.load(file)

    state = Validation(mode=args.mode)
    validate_dashboard(data, state)

    for warning in state.warnings:
        print(f"WARN: {warning}", file=sys.stderr)

    if state.errors:
        for error in state.errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    suffix = f" warnings={len(state.warnings)}" if state.warnings else ""
    print(f"OK: {args.dashboard_json}{suffix}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
