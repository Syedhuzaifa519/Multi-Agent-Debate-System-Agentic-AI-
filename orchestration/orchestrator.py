from llm.config import OrchestratorConfig
from orchestration.message_bus import MessageBus
from agents.factory import AgentFactory
from orchestration.patterns.linear import LinearPipeline
from orchestration.patterns.debate import DebatePattern
from orchestration.patterns.blackboard import BlackboardPattern
from orchestration.patterns.hierarchical import HierarchicalPattern
from models.schemas import DebateResult

class BudgetExceededError(Exception):
    pass

class DebateOrchestrator:
    def __init__(self, config: OrchestratorConfig):
        self.config = config

    async def run(self, task: str, pattern: str = "auto") -> DebateResult:
        bus = MessageBus()
        agents = AgentFactory.create_agents(bus, self.config)

        if pattern == "auto":
            pattern = await self._select_pattern(task, agents["manager"])

        if pattern == "linear":
            runner = LinearPipeline(agents, bus)
        elif pattern == "debate":
            runner = DebatePattern(agents, bus, max_rounds=self.config.max_debate_rounds, quality_threshold=self.config.quality_threshold)
        elif pattern == "blackboard":
            runner = BlackboardPattern(agents, bus)
        elif pattern == "hierarchical":
            runner = HierarchicalPattern(agents, bus)
        else:
            runner = LinearPipeline(agents, bus)

        result = await runner.run(task)
        result.pattern = pattern
        result.agent_configs = {
            "proposer": self.config.proposer_model,
            "critic": self.config.critic_model,
            "refiner": self.config.refiner_model,
            "judge": self.config.judge_model
        }
        return result

    async def _select_pattern(self, task: str, agent) -> str:
        # Lightweight request
        context = f"TASK: {task}\n\nPATTERNS:\nlinear: Simple tasks, clear progression\ndebate: Complex tasks needing iterative refinement\nblackboard: Collaborative documents\nhierarchical: Tasks that decompose into independent subtasks"
        instruction = "Classify this task and suggest ONLY ONE pattern name: linear, debate, blackboard, or hierarchical."
        
        agent.set_round(0)
        res = await agent.process(instruction, context)
        content = res.content.lower()
        
        if "debate" in content: return "debate"
        if "hierarchical" in content: return "hierarchical"
        if "blackboard" in content: return "blackboard"
        return "linear"
