# 高德地图

Official doc: https://help.aliyun.com/zh/sls/gaud-map

## Use When

- You need point map or heatmap views from geographic data.
- You need to visualize request/client/user geography.

## Expected Data Shape

- Longitude/latitude field or `ip_to_geo` result.
- Numeric value column for point size, color, or heat intensity.

## Important Options

- Map zoom/drag behavior.
- Longitude/latitude mapping.
- Numeric value column.
- Basic chart title, border, background, time display, fixed time.

## JSON/API Notes

- Observed API type: `geomappro`.
- Observed through Chrome UI chart picker item `高德地图Pro`, then SLS `GetDashboard` read-back.
- Observed query source: console builtin random sample query (`datasource: "builtin"`, `type: "random_time_line"`).
- The observed map-specific option family is `mapOption`; real geospatial queries still need longitude/latitude or IP geolocation output.

## Registry Entry

- Machine-readable shape: [chart-shape-registry.json](chart-shape-registry.json), `chartRef: "gaud-map"`.

## TypeScript Shape

```ts
type GeoMapProConsoleBuiltinQuery = {
  datasource: "builtin";
  name: string;
  type: "random_time_line";
};

interface GeoMapProObservedChart {
  title: string;
  type: "geomappro";
  display: GeoMapProObservedDisplay;
  search: {
    chartQueries: GeoMapProConsoleBuiltinQuery[];
    [key: string]: unknown;
  };
  action?: Record<string, unknown>;
}

interface GeoMapProObservedDisplay {
  xPos: number;
  yPos: number;
  width: number;
  height: number;
  actionOptions?: unknown[];
  basicOptions?: Record<string, unknown>;
  displayName?: string;
  isTimeSeries?: boolean;
  legendOption?: Record<string, unknown>;
  mapOption?: Record<string, unknown>;
  standardOption?: Record<string, unknown>;
  version?: string;
}
```

## Related Local Docs

- [scatter.md](scatter.md)
- [treemap.md](treemap.md)
