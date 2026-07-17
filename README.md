# DaemonFlow 🚀

DaemonFlow is a lightweight, local-first data pipeline orchestrator built with modern Python. It reads declarative pipeline blueprints defined in YAML, compiles them into a Directed Acyclic Graph (DAG) to determine optimal execution order, runs commands sequentially using safe subprocess isolation, and logs comprehensive analytical execution metrics to a local DuckDB instance.

---

## Key Features

*   **Declarative Blueprints:** Define tasks, commands, and dependency structures using clean, human-readable YAML configurations.
*   **Deterministic DAG Resolution:** Employs Python's native `graphlib.TopologicalSorter` to compute the correct execution sequence while safely preventing circular dependencies.
*   **Fail-Fast Execution:** Short-circuits immediately upon task failure to prevent downstream data corruption.
*   **Modern Persistence Layer:** Tracks history and execution metrics using **DuckDB**, a high-performance, in-process columnar database.
*   **Dual-Destination Logging:** Multi-streams structured log events to both `stdout` and a persistent file audit trail (`daemonflow.log`).
*   **Blazing Fast Tooling:** Built on top of **`uv`**, the ultra-fast Python package installer and workspace manager.

---

## Project Structure

```text
DaemonFlow/
│
├── src/
│   └── daemonflow/
│       ├── __init__.py
│       ├── config.py       # YAML parsing and dataclass validation
│       ├── db.py           # DuckDB metadata state engine
│       ├── engine.py       # DAG resolution & process execution runner
│       ├── logger.py       # Unified log multiplexer
│       └── main.py         # Application runtime entry point
│
├── tests/                  # 100% Green test coverage suite
│   ├── test_config.py
│   ├── test_db.py
│   ├── test_engine.py
│   ├── test_logger.py
│   └── test_main.py
│
├── pyproject.toml          # Project metadata and dependencies
├── uv.lock                 # Locked deterministic dependency tree
└── README.md
