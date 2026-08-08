import operator
from typing import Annotated, List, Optional, TypedDict
from pydantic import BaseModel, Field

class SubTask(BaseModel):
    id: str = Field(description="Unique identifier for the subtask")
    description: str = Field(description="Detailed description of what needs to be researched")
    status: str = Field(default="pending", description="Status: pending, success, or failed")

class SubgraphState(TypedDict):
    """Isolated state for the Researcher-Verifier subgraph.
    State is kept narrow to prevent context overflow during scraping."""
    task: SubTask
    output_dir: str
    research_data: Annotated[List[str], operator.add]
    loop_count: int
    feedback: Optional[str]
    local_markdown: Optional[str]

def reduce_sub_tasks(existing: List[SubTask], new: List[SubTask]) -> List[SubTask]:
    if not existing:
        return new
    existing_map = {t.id: t for t in existing}
    for t in new:
        existing_map[t.id] = t
    return list(existing_map.values())

class MasterResearchState(TypedDict):
    """The master engine state. 
    Maintains the blueprint and aggregates the forged markdowns."""
    main_goal: str
    output_dir: str
    sub_tasks: Annotated[List[SubTask], reduce_sub_tasks]
    # Reducer safely aggregates markdowns as subgraphs complete
    completed_markdowns: Annotated[List[str], operator.add]
    supervisor_loop_count: int
    final_combined_markdown: Optional[str]
