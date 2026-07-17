from datetime import datetime
import duckdb
from src.daemonflow.engine import PipelineRunResult, TaskResult

DEFAULT_DB_PATH = "daemonflow.duckdb"

def get_connection(db_path: str = DEFAULT_DB_PATH) -> duckdb.DuckDBPyConnection:
    """Returns an active connection to the DuckDB instance."""
    return duckdb.connect(db_path)

def init_db(db_path: str = DEFAULT_DB_PATH) -> None:
    """Initialises columnar tracking tables and required sequences if they do not exist."""
    with get_connection(db_path) as conn:
        # Create sequences for autoincrement functionality
        conn.execute("CREATE SEQUENCE IF NOT EXISTS seq_pipeline_run_id;")
        conn.execute("CREATE SEQUENCE IF NOT EXISTS seq_task_run_id;")
        
        # Create pipeline runs table using the sequence
        conn.execute("""
            CREATE TABLE IF NOT EXISTS pipeline_runs (
                id INTEGER DEFAULT nextval('seq_pipeline_run_id'),
                pipeline_name VARCHAR NOT NULL,
                status VARCHAR NOT NULL,
                start_time TIMESTAMP NOT NULL,
                end_time TIMESTAMP NOT NULL
            );
        """)
        
        # Create task runs table using the sequence
        conn.execute("""
            CREATE TABLE IF NOT EXISTS task_runs (
                id INTEGER DEFAULT nextval('seq_task_run_id'),
                pipeline_run_id INTEGER NOT NULL,
                task_name VARCHAR NOT NULL,
                status VARCHAR NOT NULL,
                exit_code INTEGER NOT NULL,
                stdout VARCHAR,
                stderr VARCHAR
            );
        """)

def record_pipeline_run(result: PipelineRunResult, start_time: datetime, end_time: datetime, db_path: str = DEFAULT_DB_PATH) -> int:
    """Writes a completed pipeline execution and its granular task metrics into the database."""
    init_db(db_path)
    
    with get_connection(db_path) as conn:
        # 1. Insert pipeline run metadata and capture the generated ID
        res = conn.execute("""
            INSERT INTO pipeline_runs (pipeline_name, status, start_time, end_time)
            VALUES (?, ?, ?, ?)
            RETURNING id;
        """, (result.pipeline_name, result.status, start_time, end_time)).fetchone()
        
        pipeline_run_id = res[0] if res else 0
        
        # 2. Insert each individual task execution result
        for task_res in result.task_results:
            conn.execute("""
                INSERT INTO task_runs (pipeline_run_id, task_name, status, exit_code, stdout, stderr)
                VALUES (?, ?, ?, ?, ?, ?);
            """, (
                pipeline_run_id,
                task_res.task_name,
                task_res.status,
                task_res.exit_code,
                task_res.stdout,
                task_res.stderr
            ))
            
        return pipeline_run_id