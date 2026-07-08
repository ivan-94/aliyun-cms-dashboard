# 交叉表

Official doc: https://help.aliyun.com/zh/sls/cross-table

## Use When

- You need pivot-table style analysis across two dimensions.
- You need per-time-bucket by category matrices, such as request method by minute.

## Expected Data Shape

- Aggregate column, category column, and metric column.
- Example shape: `minute`, `request_method`, `c`.

## Important Options

- Aggregate column.
- Category column.
- Metric column.
- Header names, color scheme, thresholds, and field overrides.

## JSON/API Notes

- Observed API type: `crosstable`.
- Observed through Chrome UI chart picker item `交叉表`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- Observed options overlap table panels but use API type `crosstable`.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "cross-table"`.

## TypeScript Shape

```ts
type CrossTableConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface CrossTableObservedChart {
  title: string;
  type: "crosstable";
  display: CrossTableObservedDisplay;
  search: {
    chartQueries: CrossTableConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface CrossTableObservedDisplay {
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

- [table.md](table.md)
- [histogram.md](histogram.md)
