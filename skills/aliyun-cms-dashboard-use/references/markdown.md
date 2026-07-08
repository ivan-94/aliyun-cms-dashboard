# Markdown 图表

Official doc: https://help.aliyun.com/zh/sls/manage-a-markdown-chart

## Use When

- You need dashboard instructions, section notes, runbook links, owner/contact info, or explanatory context.
- You need links to quick queries, dashboards, or external documents.
- You need static images or media in the dashboard.

## Expected Data Shape

- Usually no query result is needed.
- Can be combined with query-backed content when the console supports it, but keep generated dashboards simple unless verified.

## Important Options

- Markdown content.
- Horizontal and vertical centering.
- Basic chart title, border, background, time display, fixed time.

## JSON/API Notes

- Observed API type: `markdownpro`.
- Observed through Chrome UI chart picker item `Markdown Pro`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- Observed Markdown content lives in `display.markdownStr`; do not put secrets or credentials in this string.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "markdown"`.

## TypeScript Shape

```ts
type MarkdownProConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface MarkdownProObservedChart {
  title: string;
  type: "markdownpro";
  display: MarkdownProObservedDisplay;
  search: {
    chartQueries: MarkdownProConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface MarkdownProObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
  actionOptions?: unknown[];
  basicOptions?: Record<string, unknown>;
  displayName?: string;
  isTimeSeries?: boolean;
  markdownStr?: string;
  standardOption?: Record<string, unknown>;
  version?: string;
}
```

## Related Local Docs

- [index.md](index.md)
