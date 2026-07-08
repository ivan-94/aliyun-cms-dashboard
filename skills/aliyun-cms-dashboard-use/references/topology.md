# 拓扑图

Official doc: https://help.aliyun.com/zh/sls/topology-chart

## Use When

- You need service dependency, module dependency, call graph, or data-flow views.
- You want users to understand architecture and relationships rather than metric trends.

## Expected Data Shape

- Child node id, child node type, parent node id, parent node type.
- Optional fields may carry labels, weights, or status if verified in console/API output.

## Important Options

- Child node type and ID fields.
- Parent node type and ID fields.
- Layout: force-directed, hierarchical, or circular.

## JSON/API Notes

- Observed API type: `topologypro`.
- Observed through Chrome UI chart picker item `拓扑图`, then SLS `GetDashboard` read-back.
- Observed query source: console default empty logstore placeholder (`datasource: "logstore"`, `tokenQuery: ""`).
- The default console query is an empty logstore placeholder accepted by the Dashboard API; topology panels that must show real data should replace it with project/logstore/query fields.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "topology"`.

## TypeScript Shape

```ts
type TopologyProConsolePlaceholderQuery = {
  datasource: "logstore";
  name: string;
  tokenQuery: "";
};

interface TopologyProObservedChart {
  title: string;
  type: "topologypro";
  display: TopologyProObservedDisplay;
  search: {
    chartQueries: TopologyProConsolePlaceholderQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface TopologyProObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
  actionOptions?: unknown[];
  basicOptions?: Record<string, unknown>;
  dataOption?: Record<string, unknown>;
  displayName?: string;
  documentLinkOption?: Record<string, unknown>;
  edgeFieldOptions?: unknown[];
  fieldOptions?: unknown[];
  graphOptions?: Record<string, unknown>;
  layout?: string;
  legendOption?: Record<string, unknown>;
  standardOption?: Record<string, unknown>;
  thresholdOption?: Record<string, unknown>;
  tooltipOption?: Record<string, unknown>;
  topoGraphOptions?: Record<string, unknown>;
  valueMappingOption?: unknown[];
  version?: number;
  xAxisOption?: Record<string, unknown>;
  yAxisOption?: Record<string, unknown>;
  zIndex?: number;
}
```

## Related Local Docs

- [sankey.md](sankey.md)
- [line.md](line.md)
