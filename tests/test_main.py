import os
import pytest
from src.daemonflow.main import run_pipeline

def test_end_to_end_pipeline_execution(tmp_path):
    # Create a real temporary blueprint file to run
    yaml_content = """
    pipeline:
      name: "e2e_smoke_test"
    tasks:
      - name: "step_one"
        command: "echo 'Step One Processing'"
      - name: "step_two"
        command: "echo 'Step Two Processing'"
        depends_on:
          - "step_one"
    """
    blueprint_file = tmp_path / "daemonflow.yaml"
    blueprint_file.write_text(yaml_content)

    # Execute our entry point method
    exit_code = run_pipeline(str(blueprint_file))

    # Assertions
    assert exit_code == 0
    # Confirm our DuckDB local metadata storage file gets automatically provisioned
    assert os.path.exists("daemonflow.duckdb")