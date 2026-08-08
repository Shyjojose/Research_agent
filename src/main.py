import os
from src.graph import graph

def run_research():
    goal = "Research a the technologies that are there to replace helio ui library to create rich line and floor visulization. the will be high streamed data and with periodic times"
    safe_goal = goal.replace(" ", "_").lower()
    output_dir = os.path.join(os.getcwd(), f"output_{safe_goal}")
    os.makedirs(output_dir, exist_ok=True)
    
    initial_state = {
        "main_goal": goal,
        "output_dir": output_dir,
        "sub_tasks": [],
        "completed_markdowns": [],
        "supervisor_loop_count": 0,
        "final_combined_markdown": ""
    }
    
    print(f"=== INITIATING RESEARCH: {initial_state['main_goal']} ===\n")
    
    # Stream the graph execution to observe the nodes running
    try:
        for event in graph.stream(initial_state, stream_mode="updates"):
            for node_name, node_state in event.items():
                print(f"[{node_name}] Executed.")
                if not node_state:
                    continue
                if "sub_tasks" in node_state:
                    print(f"  Generated {len(node_state['sub_tasks'])} sub-tasks.")
                if "local_markdown" in node_state:
                    print(f"  Researcher scraped and generated markdown.")
                if "feedback" in node_state:
                    print(f"  Verifier output feedback.")
    except Exception as e:
        import traceback
        traceback.print_exc()
        print(f"CRITICAL FAULT: {e}")

if __name__ == "__main__":
    run_research()
