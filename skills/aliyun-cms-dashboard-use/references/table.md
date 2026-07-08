# 表格

Official doc: https://help.aliyun.com/zh/sls/table/

## Use When

- You need exact rows, dimensions, labels, endpoint names, error samples, or TopN lists.
- You need searchable/filterable tabular output rather than a shape-first visualization.
- You need to inspect multiple query results in one panel.

## Expected Data Shape

- Any tabular query result.
- Common TopN shape: `label`, optional grouping fields, numeric `value`.
- Keep aliases stable and human-readable because table headers are part of the chart.

## Important Options

- Display mode: pagination or equal-height rows.
- Row height, column width, minimum column width.
- Cell display: text, highlight, mini chart, progress bar.
- Footer/total rows and table header visibility.
- Search/filter and value mapping.

## JSON/API Notes

- Observed API type: `tablepro`.
- Observed through Chrome UI chart picker item `表格Pro`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- For generated dashboards, table remains the safest fallback when a richer visualization shape is uncertain.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "table"`.

## TypeScript Shape

```ts
type TableProConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface TableProObservedChart {
  title: string;
  type: "tablepro";
  display: TableProObservedDisplay;
  search: {
    chartQueries: TableProConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface TableProObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
  actionOptions?: unknown[];
  basicOptions?: Record<string, unknown>;
  columnOptions?: Record<string, unknown>;
  dataOption?: Record<string, unknown>;
  displayName?: string;
  graphOptions?: Record<string, unknown>;
  legendOption?: Record<string, unknown>;
  standardOption?: Record<string, unknown>;
  tableOptions?: Record<string, unknown>;
  tooltipOption?: Record<string, unknown>;
  version?: string;
  xAxisOption?: Record<string, unknown>;
  yAxisOption?: Record<string, unknown>;
}
```

## Related Local Docs

- [index.md](index.md)
- [sls-dashboard-json-model.md](sls-dashboard-json-model.md)
