from datetime import datetime
import os
import pytest
from src.daemonflow.engine import PipelineRunResult, TaskResult
from src.daemonflow.db import init_db, record_pipeline_run, get_connection

def test_duckdb_initialization_and_recording(tmp_path):
    # Set up a temporary database file path
    test_db = str(tmp_path / "test_metadata.duckdb")
    
    # Mock an execution result payload
    mock_task = TaskResult(
        task_name="extract_data",
        status="SUCCESS",
        exit_code=0,
        stdout="Extracted 100 records",
        stderr=""
    )
    mock_result = PipelineRunResult(
        pipeline_name="test_etl",
        status="SUCCESS",
        task_results=[mock_task]
    )
    
    start_time = datetime(2026, 7, 17, 12, 0, 0)
    end_time = datetime(2026, 7, 17, 12, 5, 0)
    
    # Act: Record the metrics
    run_id = record_pipeline_run(mock_result, start_time, end_time, db_path=test_db)
    
    # Assert: Verify database tables contain the correct columnar values
    assert run_id is not None
    
    with get_connection(test_db) as conn:
        # Check pipeline run row
        pipeline_row = conn.execute("SELECT pipeline_name, status FROM pipeline_runs WHERE id = ?;", (run_id,)).fetchone()
        assert pipeline_row is not None
        assert pipeline_row[0] == "test_etl"
        assert pipeline_row[1] == "SUCCESS"
        
        # Check task run row
        task_row = conn.execute("SELECT task_name, status, exit_code, stdout FROM task_runs WHERE pipeline_run_id = ?;", (run_id,)).fetchone()
        assert task_row is not None
        assert task_row[0] == "extract_data"
        assert task_row[1] == "SUCCESS"
        assert task_row[2] == 0
        assert task_row[3] == "Extracted 100 records"