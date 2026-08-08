import os
import uuid
from typing import Annotated, List, Literal
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, END, START
from langgraph.constants import Send
from langchain_deepseek import ChatDeepSeek
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.messages import HumanMessage, SystemMessage

from src.state import MasterResearchState, SubgraphState, SubTask
from src.tools import RESEARCHER_TOOLS
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

deepseek_llm = ChatDeepSeek(model="deepseek-chat", temperature=0.2)
gemini_llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash", temperature=0.4)
researcher_agent = gemini_llm.bind_tools(RESEARCHER_TOOLS)

class SupervisorPlanOutput(BaseModel):
    sub_tasks: List[str] = Field(description="List of text descriptions for the sub-tasks.")

class VerifierOutput(BaseModel):
    status: Literal["success", "failed"]
    feedback: str

def read_prompt(filename: str) -> str:
    path = os.path.join(os.path.dirname(__file__), "prompt", filename)
    with open(path, "r") as f:
        return f.read()

def supervisor_plan_node(state: MasterResearchState):
    prompt_txt = read_prompt("supervisor_plan.md")
    completed = "\n\n".join(state.get("completed_markdowns", []))
    sys_msg = SystemMessage(content=prompt_txt.format(
        main_goal=state["main_goal"],
        completed_markdowns=completed if completed else "None yet."
    ))
    
    structured_llm = deepseek_llm.with_structured_output(SupervisorPlanOutput)
    result = structured_llm.invoke([sys_msg])
    
    new_tasks = []
    for desc in result.sub_tasks:
        new_tasks.append(SubTask(id=str(uuid.uuid4()), description=desc, status="pending"))
    
    return {
        "sub_tasks": new_tasks, 
        "supervisor_loop_count": state.get("supervisor_loop_count", 0) + 1
    }

def parallel_router(state: MasterResearchState) -> List[Send]:
    sends = []
    for task in state["sub_tasks"]:
        if task.status != "success":
            sub_state = SubgraphState(
                task=task,
                output_dir=state["output_dir"],
                research_data=[],
                loop_count=0,
                feedback="",
                local_markdown=""
            )
            sends.append(Send("research_task_node", sub_state))
    return sends

def research_task_node(state: SubgraphState) -> dict:
    """Executes the research and verify loop internally for this subtask."""
    task = state["task"]
    research_prompt = read_prompt("researcher.md")
    verifier_prompt = read_prompt("verifier.md")
    
    feedback = "None"
    local_markdown = ""
    status = "failed"
    
    for i in range(2):
        sys_msg = SystemMessage(content=research_prompt.format(
            sub_task_description=task.description,
            feedback=feedback
        ))
        
        messages = [sys_msg, HumanMessage(content="Begin research. Call your search tools if needed, then output markdown.")]
        
        for _ in range(4): # Tool call loop
            ai_msg = researcher_agent.invoke(messages)
            messages.append(ai_msg)
            if not ai_msg.tool_calls:
                break
            for tool_call in ai_msg.tool_calls:
                tool_func = next((t for t in RESEARCHER_TOOLS if t.name == tool_call["name"]), None)
                if tool_func:
                    tool_res = tool_func.invoke(tool_call["args"])
                    from langchain_core.messages import ToolMessage
                    messages.append(ToolMessage(content=str(tool_res), tool_call_id=tool_call["id"]))
        
        local_markdown = str(messages[-1].content) if messages[-1].content else "No markdown generated."
        
        v_sys_msg = SystemMessage(content=verifier_prompt.format(
            sub_task_description=task.description,
            local_markdown=local_markdown
        ))
        structured_llm = deepseek_llm.with_structured_output(VerifierOutput)
        v_result = structured_llm.invoke([v_sys_msg])
        
        if v_result.status == "success":
            status = "success"
            break
        else:
            feedback = v_result.feedback
            
    task.status = status
    update = {"sub_tasks": [task]}
    if status == "success":
        update["completed_markdowns"] = [local_markdown]
        file_path = os.path.join(state["output_dir"], f"subtask_{task.id[:8]}.md")
        with open(file_path, "w") as f:
            f.write(local_markdown)
    return update

def supervisor_combine_node(state: MasterResearchState):
    prompt_txt = read_prompt("supervisor_combine.md")
    completed = "\n\n".join(state.get("completed_markdowns", []))
    sys_msg = SystemMessage(content=prompt_txt.format(
        main_goal=state["main_goal"],
        completed_markdowns=completed
    ))
    result = deepseek_llm.invoke([sys_msg])
    final_md = result.content
    with open(os.path.join(state["output_dir"], "aggregate.md"), "w") as f:
        f.write(final_md)
    return {"final_combined_markdown": final_md}

def analyzer_node(state: MasterResearchState):
    prompt_txt = read_prompt("analyzer.md")
    sys_msg = SystemMessage(content=prompt_txt.format(
        final_combined_markdown=state["final_combined_markdown"]
    ))
    result = deepseek_llm.invoke([sys_msg])
    html = result.content
    if html.startswith("```html"):
        html = html[7:-3]
    with open(os.path.join(state["output_dir"], "index.html"), "w") as f:
        f.write(html.strip())
    return {"final_combined_markdown": state["final_combined_markdown"]}

def check_loop(state: MasterResearchState):
    return {}

def main_loop_router(state: MasterResearchState) -> Literal["supervisor_plan_node", "supervisor_combine_node"]:
    all_success = all(t.status == "success" for t in state.get("sub_tasks", []))
    if all_success or state.get("supervisor_loop_count", 0) >= 3:
        return "supervisor_combine_node"
    return "supervisor_plan_node"

builder = StateGraph(MasterResearchState)
builder.add_node("supervisor_plan_node", supervisor_plan_node)
builder.add_node("research_task_node", research_task_node)
builder.add_node("check_loop", check_loop)
builder.add_node("supervisor_combine_node", supervisor_combine_node)
builder.add_node("analyzer_node", analyzer_node)

builder.add_edge(START, "supervisor_plan_node")
builder.add_conditional_edges("supervisor_plan_node", parallel_router, ["research_task_node"])
builder.add_edge("research_task_node", "check_loop")
builder.add_conditional_edges("check_loop", main_loop_router)
builder.add_edge("supervisor_combine_node", "analyzer_node")
builder.add_edge("analyzer_node", END)

graph = builder.compile()
