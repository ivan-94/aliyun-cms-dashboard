# 词云

Official doc: https://help.aliyun.com/zh/sls/display-query-results-on-a-word-cloud

## Use When

- You need a quick visual of keyword frequency or dominant text terms.
- You need a qualitative overview rather than exact comparison.

## Expected Data Shape

- Word/text column plus numeric weight.
- Example shape: `region`, `cnt`.

## Important Options

- Word column.
- Numeric value column.
- Layout: rectangle or spiral.
- Font style, font, color scheme, rotation angle.

## JSON/API Notes

- Observed API type: `cloudwordPro`.
- Observed through Chrome UI chart picker item `词云`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- The API type preserves the mixed-case spelling `cloudwordPro`; chart titles still need lowercase generated IDs.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "word-cloud"`.

## TypeScript Shape

```ts
type CloudwordProConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface CloudwordProObservedChart {
  title: string;
  type: "cloudwordPro";
  display: CloudwordProObservedDisplay;
  search: {
    chartQueries: CloudwordProConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface CloudwordProObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
  actionOptions?: unknown[];
  basicOptions?: Record<string, unknown>;
  dataOption?: Record<string, unknown>;
  displayName?: string;
  graphOptions?: Record<string, unknown>;
  isTimeSeries?: boolean;
  legendOption?: Record<string, unknown>;
  standardOption?: Record<string, unknown>;
  thresholdOption?: Record<string, unknown>;
  tooltipOption?: Record<string, unknown>;
  valueMappingOption?: unknown[];
  wordCloudConfig?: Record<string, unknown>;
  xAxisOption?: Record<string, unknown>;
  yAxisOption?: Record<string, unknown>;
}
```

## Related Local Docs

- [treemap.md](treemap.md)
- [bar-gauge.md](bar-gauge.md)
