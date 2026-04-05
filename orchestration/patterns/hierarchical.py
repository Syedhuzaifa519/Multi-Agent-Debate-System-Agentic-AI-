import asyncio
import json
from orchestration.message_bus import MessageBus
from models.schemas import DebateResult, Subtask
from communication.message import MessageRole
import re

class HierarchicalPattern:
    def __init__(self, agents: dict, message_bus: MessageBus):
        self.manager = agents["manager"]
        self.worker = agents["proposer"]  # Reusing proposer as a generic worker for simplicity
        self.judge = agents["judge"]
        self.bus = message_bus

    def _parse_decomposition(self, decomposition_text: str) -> list[Subtask]:
        try:
            # simple extract
            match = re.search(r'\{.*\}', decomposition_text, re.DOTALL)
            if match:
                data = json.loads(match.group(0))
                return [Subtask(**t) for t in data.get("subtasks", [])]
        except Exception as e:
            print(f"Failed to parse subtasks: {e}")
        # dummy fallback
        return [Subtask(id=1, description="Complete task as initially intended", assigned_to="worker_1")]

    async def run(self, task: str) -> DebateResult:
        self.manager.set_round(1)
        
        decomposition = await self.manager.process(
            instruction="""Decompose this task into 2-4 independent subtasks.
            Output as JSON: {"subtasks": [{"id": 1, "description": "...", "assigned_to": "worker_1"}]}""",
            context=f"TASK: {task}"
        )
        
        subtasks = self._parse_decomposition(decomposition.content)
        
        # Parallel execution
        self.worker.set_round(2)
        worker_tasks = [
            self.worker.process(
                instruction=f"Complete this subtask thoroughly: {st.description}",
                context=f"ORIGINAL TASK: {task}\nYOUR SUBTASK: {st.description}"
            )
            for st in subtasks
        ]
        worker_results = await asyncio.gather(*worker_tasks)
        
        # Synthesis
        self.manager.set_round(3)
        worker_context = "\n\n".join([
            f"SUBTASK {i+1} RESULT ({st.description}):\n{result.content}"
            for i, (st, result) in enumerate(zip(subtasks, worker_results))
        ])

        synthesis = await self.manager.process(
            instruction="Synthesize all subtask results into a single, coherent final output.",
            context=f"TASK: {task}\n\n{worker_context}"
        )

        # Judge
        self.judge.set_round(4)
        judgment_msg = await self.judge.process(
            instruction="Evaluate the synthesized document. Score and provide your verdict.",
            context=f"TASK: {task}\n\nSYNTHESIS:\n{synthesis.content}"
        )
        parsed = self.judge.parse_judgment(judgment_msg.content)

        return DebateResult(
            pattern="hierarchical",
            final_output=synthesis.content,
            judgment=parsed,
            transcript=self.bus.get_transcript(),
            rounds=4,
            total_tokens=self.bus.total_tokens,
            total_cost=self.bus.total_cost,
        )
