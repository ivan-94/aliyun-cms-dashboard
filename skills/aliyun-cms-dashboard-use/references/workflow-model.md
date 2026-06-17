# Workflow Model

Use this reference to keep Alibaba Cloud CMS/SLS dashboard work split into three stable phases:

```text
setup -> prepare -> create-and-deploy
```

## Phase Boundaries

`setup` verifies the local and cloud access environment. It may inspect CLI versions, command availability, credential presence, region, workspace visibility, and minimal read-only API calls. It must not discover product-specific dashboard ingredients or create dashboards.

`prepare` discovers dashboard ingredients. It maps workspace, SLS project, Prometheus instances, source IDs, metrics, labels, series, query probes, and keep/drop decisions. It must not create or update dashboards.

`create-and-deploy` turns an inventory and dashboard goal into a dashboard JSON artifact, validates it, deploys it when explicitly authorized, reads it back, checks shape and data, and repairs in a bounded loop.

## Artifact Flow

```text
setup_report
-> inventory_json + inventory_report + probe_results
-> dashboard_json + local_validation_report
-> deploy_result + readback_dashboard + feedback_loop_report
```

The repository artifacts are the source of truth:

- setup report for environment facts
- inventory for data sources and probe evidence
- dashboard source or generated SLS Dashboard JSON for intended state
- validation report for local gates
- read-back dashboard for deployed-state evidence

The cloud dashboard is a deployed artifact, not the source of truth. If a dashboard is changed manually in the console, read it back and decide whether to update the repository source, regenerate, or overwrite the cloud copy.

## Source Manifest Expectations

Persistent reports should include:

- original user goal
- region, workspace, SLS project, and dashboardName
- CLI/OpenAPI commands used
- source IDs and datasource mappings
- query probes and time ranges
- generated dashboard JSON path
- deployment and read-back evidence
- unresolved risks and next action

Never summarize a source without preserving a path, URL, command, or reproducible query that lets the next agent re-read it.
