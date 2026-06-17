# Validation And Feedback Loop

Use this loop when creating or updating an Alibaba Cloud CMS/SLS dashboard:

```text
generate
-> local validate
-> dry-run or deploy
-> read back
-> inspect shape, diff, and query data
-> repair
-> redeploy
-> record
```

## Local Validation

Always validate before deploy:

```bash
python3 -m json.tool <dashboard.json> >/dev/null
python3 scripts/validate_sls_dashboard.py <dashboard.json>
```

If `uvx` is available, optionally validate against JSON Schema:

```bash
uvx --from check-jsonschema check-jsonschema \
  --schemafile schemas/sls-dashboard-subset.schema.json \
  <dashboard.json>
```

## Dry Run

Without explicit write authorization, stop after local validation and return:

- dashboard JSON path or content summary
- validation report
- intended project and dashboardName
- exact write command that would be used

## Deploy

Only deploy after explicit write authorization:

```bash
aliyun sls CreateDashboard --project <project> --body '<dashboard-json>' --region <region>
aliyun sls UpdateDashboard --project <project> --dashboardName <dashboardName> --body '<dashboard-json>' --region <region>
```

Delete requires a separate explicit authorization.

## Read Back

Read the deployed dashboard after create or update:

```bash
aliyun sls GetDashboard --project <project> --dashboardName <dashboardName> --region <region>
```

Inspect:

- chart count and chart types
- required fields
- datasource clusterId, uid, and regionId
- layout overlap or unexpected position changes
- query expressions preserved

## Query Probe

Probe representative queries with `aliyun cms2 metric promql query` or `query-range`. Record:

- query
- source ID
- time range
- result count
- sample labels and values
- warnings or error codes
- keep/drop/needs-review decision

## Repair Loop

Run at most three repair iterations by default. Stop early when:

- local validation passes
- deploy succeeds
- read-back shape matches expected supported subset
- representative query probes return acceptable data or are explicitly accepted as empty

If still failing, report a concrete blocked reason:

- unsupported schema or chart type
- missing or ambiguous source ID
- PromQL returns no data across expanded windows
- permission failure
- API/CLI command shape changed
- cloud read-back differs from supported model
