import pytest
from src.daemonflow.config import load_blueprint, PipelineConfigError

def test_load_valid_blueprint(tmp_path):
    # Create a valid temporary configuration file
    yaml_content = """
    pipeline:
      name: "test_pipeline"
    tasks:
      - name: "task_a"
        command: "echo 'hello'"
      - name: "task_b"
        command: "echo 'world'"
        depends_on:
          - "task_a"
    """
    config_file = tmp_path / "daemonflow.yaml"
    config_file.write_text(yaml_content)

    blueprint = load_blueprint(str(config_file))
    
    assert blueprint.name == "test_pipeline"
    assert len(blueprint.tasks) == 2
    assert blueprint.tasks[1].depends_on == ["task_a"]


def test_missing_dependency_raises_error(tmp_path):
    # Task references a dependency that doesn't exist
    yaml_content = """
    pipeline:
      name: "bad_pipeline"
    tasks:
      - name: "task_b"
        command: "echo 'world'"
        depends_on:
          - "non_existent_task"
    """
    config_file = tmp_path / "daemonflow.yaml"
    config_file.write_text(yaml_content)

    with pytest.raises(PipelineConfigError) as exc_info:
        load_blueprint(str(config_file))
    
    assert "does not exist in the pipeline definition" in str(exc_info.value)