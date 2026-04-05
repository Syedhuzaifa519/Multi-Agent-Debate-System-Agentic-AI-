import asyncio
from evaluation.baseline_runner import BaselineRunner
from orchestration.orchestrator import DebateOrchestrator
from llm.config import OrchestratorConfig
from orchestration.message_bus import MessageBus
from agents.factory import AgentFactory
from models.schemas import DebateResult
import json

class ABTester:
    def __init__(self, config: OrchestratorConfig):
        self.config = config
        self.orchestrator = DebateOrchestrator(config)
        self.baseline = BaselineRunner(config)

    async def run_ab_test(self, tasks: list[str], n_trials: int = 1) -> dict:
        results = []
        for task in tasks:
            for i in range(n_trials):
                print(f"Running Task: {task[:50]}... Trial {i+1}/{n_trials}")
                
                single = await self.baseline.run_single_agent(task)
                self_critique = await self.baseline.run_self_critique(task)
                multi = await self.orchestrator.run(task, pattern="debate")
                
                # Blind Judge all
                bus = MessageBus()
                agents = AgentFactory.create_agents(bus, self.config)
                judge = agents["judge"]
                
                # Single
                j_single = await judge.process("Evaluate this output blindly.", f"TASK: {task}\nOUTPUT:\n{single}")
                ps_single = judge.parse_judgment(j_single.content).average_score
                
                # Self
                j_self = await judge.process("Evaluate this output blindly.", f"TASK: {task}\nOUTPUT:\n{self_critique}")
                ps_self = judge.parse_judgment(j_self.content).average_score
                
                results.append({
                    "task": task[:30],
                    "single_score": ps_single,
                    "self_critique_score": ps_self,
                    "multi_score": multi.judgment.average_score,
                    "multi_cost": multi.total_cost
                })
                
        # Aggregate
        agg = {
            "avg_single": sum(r["single_score"] for r in results)/len(results),
            "avg_self": sum(r["self_critique_score"] for r in results)/len(results),
            "avg_multi": sum(r["multi_score"] for r in results)/len(results),
            "avg_multi_cost": sum(r["multi_cost"] for r in results)/len(results)
        }
        
        return agg
