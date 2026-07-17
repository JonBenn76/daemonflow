import pytest
from src.daemonflow.config import PipelineBlueprint, TaskBlueprint
from src.daemonflow.engine import resolve_execution_order, PipelineDAGError, execute_pipeline

def test_resolve_valid_dag_order():
    # Setup a standard structured multi-branch pipeline layout
    # A -> B -> D
    # A -> C -> D
    task_a = TaskBlueprint(name="task_a", command="echo A")
    task_b = TaskBlueprint(name="task_b", command="echo B", depends_on=["task_a"])
    task_c = TaskBlueprint(name="task_c", command="echo C", depends_on=["task_a"])
    task_d = TaskBlueprint(name="task_d", command="echo D", depends_on=["task_b", "task_c"])
    
    blueprint = PipelineBlueprint(
        name="valid_dag",
        tasks=[task_d, task_c, task_b, task_a] # Mixed ingestion order
    )
    
    ordered_tasks = resolve_execution_order(blueprint)
    ordered_names = [t.name for t in ordered_tasks]
    
    # Assertions
    assert len(ordered_tasks) == 4
    assert ordered_names[0] == "task_a" # Root node must run first
    assert ordered_names[-1] == "task_d" # Leaf node must run last
    # Intermediate nodes run after A but before D
    assert ordered_names.index("task_b") > ordered_names.index("task_a")
    assert ordered_names.index("task_c") > ordered_names.index("task_a")


def test_circular_dependency_raises_dag_error():
    # Setup a death loop: A -> B -> C -> A
    task_a = TaskBlueprint(name="task_a", command="echo A", depends_on=["task_c"])
    task_b = TaskBlueprint(name="task_b", command="echo B", depends_on=["task_a"])
    task_c = TaskBlueprint(name="task_c", command="echo C", depends_on=["task_b"])
    
    blueprint = PipelineBlueprint(name="cycle_dag", tasks=[task_a, task_b, task_c])
    
    with pytest.raises(PipelineDAGError) as exc_info:
        resolve_execution_order(blueprint)
        
    assert "Circular dependency loop detected" in str(exc_info.value)

def test_execute_pipeline_success():
    task_1 = TaskBlueprint(name="first", command="echo 'Hello'")
    task_2 = TaskBlueprint(name="second", command="echo 'World'", depends_on=["first"])
    blueprint = PipelineBlueprint(name="success_run", tasks=[task_1, task_2])
    
    result = execute_pipeline(blueprint)
    
    assert result.status == "SUCCESS"
    assert len(result.task_results) == 2
    assert result.task_results[0].stdout == "'Hello'" or result.task_results[0].stdout == "Hello"


def test_execute_pipeline_fail_fast():
    # task_fail deliberately returns a non-zero exit status via exit 1
    task_fail = TaskBlueprint(name="bad_task", command="python -c 'import sys; sys.exit(1)'")
    task_blocked = TaskBlueprint(name="blocked_task", command="echo 'Should not run'", depends_on=["bad_task"])
    
    blueprint = PipelineBlueprint(name="fail_run", tasks=[task_fail, task_blocked])
    
    result = execute_pipeline(blueprint)
    
    assert result.status == "FAILED"
    assert len(result.task_results) == 1  # The blocked task should never have been executed
    assert result.task_results[0].task_name == "bad_task"
    assert result.task_results[0].status == "FAILED"