from graphlib import TopologicalSorter, CycleError
from typing import List
from src.daemonflow.config import PipelineBlueprint, TaskBlueprint, PipelineConfigError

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