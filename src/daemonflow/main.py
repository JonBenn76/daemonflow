from datetime import datetime
import os
import sys
from src.daemonflow.config import load_blueprint, PipelineConfigError
from src.daemonflow.engine import execute_pipeline
from src.daemonflow.db import record_pipeline_run
from src.daemonflow.logger import setup_logger

def run_pipeline(blueprint_path: str) -> int:
    """
    The main execution harness for DaemonFlow.
    Loads the blueprint, runs the DAG sequence, logs steps, and logs metrics to DuckDB.
    Returns 0 on success, 1 on failure.
    """
    logger = setup_logger(name="DaemonFlow")
    logger.info(f"Starting DaemonFlow execution engine for: {blueprint_path}")

    start_time = datetime.now()

    try:
        # 1. Ingest and validate configuration
        blueprint = load_blueprint(blueprint_path)
        logger.info(f"Successfully loaded and validated pipeline blueprint: '{blueprint.name}'")
        
        # 2. Execute the DAG tasks sequentially
        logger.info(f"Resolving dependency graph and executing {len(blueprint.tasks)} tasks...")
        run_result = execute_pipeline(blueprint)
        
        end_time = datetime.now()

        # 3. Log results transparently to stdout/file
        for task_res in run_result.task_results:
            logger.info(f"Task '{task_res.task_name}' finished with status: {task_res.status} (Exit Code: {task_res.exit_code})")
            if task_res.stdout:
                logger.debug(f"[{task_res.task_name} stdout]: {task_res.stdout}")
            if task_res.stderr:
                logger.error(f"[{task_res.task_name} stderr]: {task_res.stderr}")

        # 4. Record run metrics to DuckDB
        run_id = record_pipeline_run(run_result, start_time, end_time)
        logger.info(f"Pipeline run metrics safely persisted to DuckDB (Run ID: {run_id})")

        if run_result.status == "FAILED":
            logger.error(f"Pipeline execution failed for '{blueprint.name}'. Short-circuit active.")
            return 1

        logger.info(f"Pipeline '{blueprint.name}' completed successfully in {end_time - start_time}.")
        return 0

    except PipelineConfigError as e:
        logger.error(f"Configuration or validation error: {e}")
        return 1
    except Exception as e:
        logger.critical(f"Unhandled pipeline exception encountered: {e}", exc_info=True)
        return 1

if __name__ == "__main__":
    # Expect a path to the daemonflow.yaml file as an argument
    if len(sys.argv) < 2:
        print("Usage: uv run python -m src.daemonflow.main <path_to_blueprint.yaml>")
        sys.exit(1)
        
    exit_code = run_pipeline(sys.argv[1])
    sys.exit(exit_code)