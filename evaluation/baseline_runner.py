from orchestration.orchestrator import DebateOrchestrator
from llm.config import OrchestratorConfig
from orchestration.message_bus import MessageBus
from agents.factory import AgentFactory
from communication.message import MessageRole

class BaselineRunner:
    def __init__(self, config: OrchestratorConfig):
        self.config = config

    async def run_single_agent(self, task: str) -> str:
        bus = MessageBus()
        agents = AgentFactory.create_agents(bus, self.config)
        proposer = agents["proposer"]
        
        proposer.set_round(1)
        res = await proposer.process("Create a comprehensive proposal for this task.", f"TASK: {task}")
        return res.content

    async def run_self_critique(self, task: str) -> str:
        bus = MessageBus()
        agents = AgentFactory.create_agents(bus, self.config)
        proposer = agents["proposer"]
        
        # Shot 1
        proposer.set_round(1)
        res1 = await proposer.process("Create a comprehensive proposal for this task.", f"TASK: {task}")
        
        # Shot 2 - Self critique & revise
        proposer.set_round(2)
        res2 = await proposer.process(
            "Review your proposal, identify any flaws, gaps, or weaknesses, and output a complete revised version.", 
            f"TASK: {task}\n\nYOUR PROPOSAL:\n{res1.content}"
        )
        return res2.content
