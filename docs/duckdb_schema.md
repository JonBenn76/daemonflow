# DuckDB Analytical Database Schema

DaemonFlow automatically provisions a local, columnar tracking instance named `daemonflow.duckdb`. This file acts as the data dictionary defining the metadata storage layers.

---

## Database Schema Model

  +-------------------+              +-------------------+
  |   pipeline_runs   |              |     task_runs     |
  +-------------------+              +-------------------+
  | id (PK, Sequence) | <----------+ | id (PK, Sequence) |
  | pipeline_name     |            | | pipeline_run_id   |
  | status            |            | | task_name         |
  | start_time        |            | | status            |
  | end_time          |            | | exit_code         |
  +-------------------+            | | stdout            |
                                   | | stderr            |
                                   +-------------------+
---

## Table Definitions

### pipeline_runs

Stores metadata about each time a pipeline is executed.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, DEFAULT nextval('seq_pipeline_run_id') | Unique identifier for the pipeline run. |
| pipeline_name | VARCHAR | NOT NULL | The name of the pipeline as defined in the blueprint. |
| status | VARCHAR | NOT NULL | The overall status of the pipeline run (e.g., 'RUNNING', 'SUCCESS', 'FAILED'). |
| start_time | TIMESTAMP | NOT NULL | The time when the pipeline run started. |
| end_time | TIMESTAMP | NOT NULL | The time when the pipeline run finished. Null if still running. |

### task_runs

Stores metadata about each individual task execution within a pipeline run.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, DEFAULT nextval('seq_task_run_id') | Unique identifier for the task run. |
| pipeline_run_id | INTEGER | NOT NULL | Foreign key referencing `pipeline_runs.id`. |
| task_name | VARCHAR | NOT NULL | The name of the task as defined in the blueprint. |
| status | VARCHAR | NOT NULL | The status of the task run (e.g., 'PENDING', 'RUNNING', 'SUCCESS', 'FAILED'). |
| exit_code | INTEGER | NOT NULL | The exit code of the task process (0 for success). |
| stdout | VARCHAR | NULL | The standard output captured from the task execution. |
| stderr | VARCHAR | NULL | The standard error captured from the task execution. |