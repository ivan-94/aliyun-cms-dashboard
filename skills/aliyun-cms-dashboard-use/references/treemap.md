# 矩形树图

Official doc: https://help.aliyun.com/zh/sls/display-query-results-on-a-treemap-chart

## Use When

- You need part-to-whole comparison where rectangle area encodes size.
- You need quick visual comparison across many categories without exact rank labels.

## Expected Data Shape

- Category field and numeric value field.
- Example shape: `region`, `cnt`.

## Important Options

- Category field.
- Numeric value column.
- Color scheme and thresholds.
- Field overrides and interaction events.

## JSON/API Notes

- Observed API type: `treemappro`.
- Observed through Chrome UI chart picker item `矩形树图 Pro`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- The console default exposes only the common/basic display families plus `zIndex`; query-role options need more variant sampling.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "treemap"`.

## TypeScript Shape

```ts
type TreemapProConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface TreemapProObservedChart {
  title: string;
  type: "treemappro";
  display: TreemapProObservedDisplay;
  search: {
    chartQueries: TreemapProConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface TreemapProObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
  actionOptions?: unknown[];
  basicOptions?: Record<string, unknown>;
  displayName?: string;
  isTimeSeries?: boolean;
  standardOption?: Record<string, unknown>;
  version?: number;
  zIndex?: number;
}
```

## Related Local Docs

- [pie.md](pie.md)
- [word-cloud.md](word-cloud.md)
