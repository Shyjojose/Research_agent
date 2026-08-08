# Project System Memory: DeepSeek Multi-Agent System

## 🛠️ Global Development Rules
1. **Core Architecture:** Always build within `langgraph` state machines using a Supervisor-Researcher topology.
2. **Model Bindings:** Exclusively utilize `langchain-openai` bindings configured to hit the `https://deepseek.com` base URL using the `deepseek-chat` model.
3. **Data Tools:** Never use paid APIs for search. Only give agents access to the `DuckDuckGoSearchRun` tool via `langchain-community`.
4. **Data Isolation:** Sub-agents must output isolated data chunks into `research_results` dictionary blocks to prevent context-window overflow.

## 📋 Coding Restrictions
* Do not import `langchain` root modules directly; always import individual submodules (`langchain_core`, `langchain_community`).
* Avoid using standard `time.sleep()`. Implement `asyncio.sleep()` loops when dealing with DuckDuckGo rate throttling.
