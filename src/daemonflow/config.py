from dataclasses import dataclass, field
import os
from typing import List, Dict, Any
import yaml

class PipelineConfigError(Exception):
    """Custom exception raised for invalid DaemonFlow configurations."""
    pass

@dataclass(frozen=True)
class TaskBlueprint:
    name: str
    command: str
    type: str = "shell"
    description: str = ""
    depends_on: List[str] = field(default_factory=list)

@dataclass(frozen=True)
class PipelineBlueprint:
    name: str
    tasks: List[TaskBlueprint]
    description: str = ""
    settings: Dict[str, Any] = field(default_factory=dict)


def load_blueprint(file_path: str) -> PipelineBlueprint:
    """Loads, validates, and parses a daemonflow.yaml file."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Configuration file not found at: {file_path}")

    with open(file_path, "r") as f:
        try:
            config_dict = yaml.safe_load(f)
        except yaml.YAMLError as e:
            raise PipelineConfigError(f"Failed to parse invalid YAML syntax: {e}")

    if not config_dict or "pipeline" not in config_dict or "tasks" not in config_dict:
        raise PipelineConfigError("Configuration must contain root 'pipeline' and 'tasks' keys.")

    pipeline_meta = config_dict["pipeline"]
    raw_tasks = config_dict["tasks"]

    if "name" not in pipeline_meta:
        raise PipelineConfigError("Pipeline metadata must include a 'name'.")

    # 1. Parse and build task blueprints
    task_blueprints: List[TaskBlueprint] = []
    task_names = set()

    for idx, raw_task in enumerate(raw_tasks):
        if "name" not in raw_task or "command" not in raw_task:
            raise PipelineConfigError(f"Task at index {idx} is missing required 'name' or 'command' keys.")
        
        name = raw_task["name"]
        if name in task_names:
            raise PipelineConfigError(f"Duplicate task name detected: '{name}'. Task names must be unique.")
        
        task_names.add(name)
        
        task_blueprints.append(
            TaskBlueprint(
                name=name,
                command=raw_task["command"],
                type=raw_task.get("type", "shell"),
                description=raw_task.get("description", ""),
                depends_on=raw_task.get("depends_on", [])
            )
        )

    # 2. Validate structural integrity of dependencies
    for task in task_blueprints:
        for dependency in task.depends_on:
            if dependency not in task_names:
                raise PipelineConfigError(
                    f"Task '{task.name}' depends on '{dependency}', which does not exist in the pipeline definition."
                )

    return PipelineBlueprint(
        name=pipeline_meta["name"],
        description=pipeline_meta.get("description", ""),
        settings=pipeline_meta.get("settings", {}),
        tasks=task_blueprints
    )