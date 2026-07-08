# 桑基图

Official doc: https://help.aliyun.com/zh/sls/display-query-results-in-a-sankey-diagram

## Use When

- You need to visualize flow from one node set to another.
- You need request, traffic, cost, or dependency flow by source and target.

## Expected Data Shape

- `source`, `target`, and numeric `value`.
- Multiple queries can contribute different edges if verified.

## Important Options

- Start column.
- End column.
- Numeric value column.
- Link color and alignment.
- Thresholds and field overrides.

## JSON/API Notes

- Observed API type: `sankeypro`.
- Observed through Chrome UI chart picker item `桑基图`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- The observed flow-specific option family is `sankeyOptions`.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "sankey"`.

## TypeScript Shape

```ts
type SankeyProConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface SankeyProObservedChart {
  title: string;
  type: "sankeypro";
  display: SankeyProObservedDisplay;
  search: {
    chartQueries: SankeyProConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface SankeyProObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
  actionOptions?: unknown[];
  basicOptions?: Record<string, unknown>;
  displayName?: string;
  isTimeSeries?: boolean;
  sankeyOptions?: Record<string, unknown>;
  standardOption?: Record<string, unknown>;
  version?: string;
}
```

## Related Local Docs

- [topology.md](topology.md)
- [flow.md](flow.md)
