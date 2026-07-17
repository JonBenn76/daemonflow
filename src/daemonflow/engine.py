from graphlib import TopologicalSorter, CycleError
import subprocess
from typing import Dict, List
from src.daemonflow.config import PipelineBlueprint, TaskBlueprint, PipelineConfigError
from dataclasses import dataclass

@dataclass
class TaskResult:
    task_name: str
    status: str  # "SUCCESS" or "FAILED"
    exit_code: int
    stdout: str
    stderr: str

@dataclass
class PipelineRunResult:
    pipeline_name: str
    status: str  # "SUCCESS" or "FAILED"
    task_results: List[TaskResult]

class PipelineDAGError(PipelineConfigError):
    """Custom exception raised for valid syntax but invalid DAG structures (like cycles)."""
    pass

def resolve_execution_order(blueprint: PipelineBlueprint) -> List[TaskBlueprint]:
    """
    Takes a PipelineBlueprint, maps out its dependencies, and uses a
    TopologicalSorter to return a deterministic flat list of tasks in 
    the exact order they must be executed.
    
    Raises PipelineDAGError if a circular dependency (cycle) is detected.
    """
    # Create a quick-lookup dictionary mapping task names to their full blueprints
    task_map = {task.name: task for task in blueprint.tasks}
    
    # Initialize the standard library TopologicalSorter
    sorter = TopologicalSorter()
    
    # Register each task and its dependencies into the graph
    for task in blueprint.tasks:
        # graphlib expects: sorter.add(node, *predecessors)
        # So we pass the task name, and unpack its depends_on list
        sorter.add(task.name, *task.depends_on)
        
    try:
        # Prepare the graph and fetch the ordered task names
        # static_order() returns a tuple of strings representing resolved order
        ordered_names = list(sorter.static_order())
    except CycleError as e:
        # Safely intercept a circular dependency loop and throw an explicit exception
        raise PipelineDAGError(
            f"Circular dependency loop detected in pipeline '{blueprint.name}': {e}"
        )

    # Convert the sorted list of names back into our typed TaskBlueprint objects
    return [task_map[name] for name in ordered_names]


@dataclass
class TaskResult:
    task_name: str
    status: str  # "SUCCESS" or "FAILED"
    exit_code: int
    stdout: str
    stderr: str

@dataclass
class PipelineRunResult:
    pipeline_name: str
    status: str  # "SUCCESS" or "FAILED"
    task_results: List[TaskResult]


def execute_pipeline(blueprint: PipelineBlueprint) -> PipelineRunResult:
    """
    Resolves the pipeline task execution order and runs each command sequentially.
    If a task fails, execution halts immediately to protect downstream integrity.
    """
    # 1. Get our ordered execution list using our User Story 2.1 brain
    ordered_tasks = resolve_execution_order(blueprint)
    
    run_results: List[TaskResult] = []
    pipeline_status = "SUCCESS"

    # 2. Iterate through and run the tasks sequentially
    for task in ordered_tasks:
        # Execute the process safely
        result = subprocess.run(
            task.command,
            shell=True,
            capture_output=True,
            text=True
        )
        
        # Check if it succeeded
        status = "SUCCESS" if result.returncode == 0 else "FAILED"
        
        task_res = TaskResult(
            task_name=task.name,
            status=status,
            exit_code=result.returncode,
            stdout=result.stdout.strip(),
            stderr=result.stderr.strip()
        )
        run_results.append(task_res)
        
        # Halting strategy: Break immediately if a task fails
        if status == "FAILED":
            pipeline_status = "FAILED"
            break

    return PipelineRunResult(
        pipeline_name=blueprint.name,
        status=pipeline_status,
        task_results=run_results
    )