# DaemonFlow Blueprint Specification

This document provides an explicit reference guide for authoring valid pipeline blueprints in DaemonFlow. All configuration files must use valid YAML syntax and strictly adhere to the schema detailed below.

---

## Complete Schema Example

```yaml
pipeline:
  name: "daily_etl_pipeline"

tasks:
  - name: "extract_sales"
    command: "python scripts/extract.py --source api"

  - name: "transform_metrics"
    command: "python scripts/transform.py"
    depends_on:
      - "extract_sales"

  - name: "load_warehouse"
    command: "python scripts/load.py"
    depends_on:
      - "transform_metrics"
```

---

## Field Definitions

### pipeline (Required Block)

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | Yes | The name of the pipeline. |

### tasks (Required List)

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| name | string | Yes | The name of the task. |
| command | string | Yes | The command to execute. |
| depends_on | list[string] | No | The names of the tasks that must be completed before this task can start. |

## Validation & Constraint Rules

1. **Dependency Cycles**: The dependency graph must be acyclic. DaemonFlow will validate that Task A -> Task B does not create a circular dependency (e.g., Task B -> Task A).
2. **Missing Task References**: If a task lists another task in its `depends_on` field, that referenced task must also exist in the `tasks` list. DaemonFlow will validate that all dependencies are resolvable.
3. **Duplicate Task Names**: Task names must be unique within a pipeline. DaemonFlow will validate that there are no duplicate task names.
4. **Empty Fields**: The `name` and `command` fields are required and cannot be empty. DaemonFlow will validate that these fields are not empty.
5. **Valid YAML Syntax**: The blueprint file must be valid YAML. DaemonFlow will validate that the YAML syntax is valid.


## Error Handling & Logging

- **Dependency Cycles**: DaemonFlow will log an error message and exit if a dependency cycle is detected.
- **Missing Task References**: DaemonFlow will log an error message and exit if a task reference is not found.
- **Duplicate Task Names**: DaemonFlow will log an error message and exit if a duplicate task name is found.
- **Empty Fields**: DaemonFlow will log an error message and exit if a required field is empty.
- **Invalid YAML Syntax**: DaemonFlow will log an error message and exit if the YAML syntax is invalid.