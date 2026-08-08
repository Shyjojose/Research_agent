Act as a Senior coder and implement the below tasks to build and research agent 

# Architecture
- make multiagent research agent system with a supervisor, research and verifier, analyzer agent using langgrpah 
- the supervisor agent used deepseeek-v3 the fronier model for supervisor node
- the scrapping and massive text and compilation smaller model maybe gemini lower model
- verifier uses deep seek 
- make the supervisor (deepSeek V3) spawn webscrape synthesize markdown and wipe context, reads unified markdowns of subagents and make a new better markdown file 
- with this markdown file analyzer write a simple html css and js website is created to visualize the data based on the master markdown aggregated small research agent. 
- keep the MasterResearchState read only and available to the verifer 
- the research agent uses langgraph subgraphs to own isolated state to understand subtask and goal and the verifyer will check the task needed so that it can write a markdown if not give feedback to steer focus and repeat loop 2 times 
- the small markdowns are then analysed by supervisor deep agent when all the sub state agent loops are finished to write the combined markdown.
- create a prompt/ folder in the project use clean markdown or yaml use place holders to inject variables these will be system prompt for agent that loads dynamicaly and main prompt 
- there should be a dynamic planning mode with supervisor agent before handing over to research supervisor subagent loops. the supervisor should **have the power to evolve and optimize the blueprint based on what researcher find**
- the maximum loop of supervisor loop with parellel then subagents verifer loop is 3 and then sequential with the analyzer agent. 