from orchestration.message_bus import MessageBus
from models.schemas import DebateResult
from communication.message import MessageRole
import json

class LinearPipeline:
    def __init__(self, agents: dict, message_bus: MessageBus):
        self.proposer = agents["proposer"]
        self.critic = agents["critic"]
        self.refiner = agents["refiner"]
        self.judge = agents["judge"]
        self.bus = message_bus

    async def run(self, task: str) -> DebateResult:
        # Round 1: Propose
        self.proposer.set_round(1)
        context = f"TASK: {task}"
        proposal = await self.proposer.process(
            instruction="Create a comprehensive proposal for this task.",
            context=context
        )

        # Round 2: Critique
        self.critic.set_round(2)
        context = self.bus.format_context_for_agent(MessageRole.CRITIC)
        critique = await self.critic.process(
            instruction="Review the proposal thoroughly. Find all issues.",
            context=context
        )

        # Round 3: Refine
        self.refiner.set_round(3)
        context = self.bus.format_context_for_agent(MessageRole.REFINER)
        refined = await self.refiner.process(
            instruction="Improve the proposal based on the critique. Produce a complete refined version.",
            context=context
        )

        # Round 4: Judge
        self.judge.set_round(4)
        context = self.bus.format_context_for_agent(MessageRole.JUDGE)
        judgment_msg = await self.judge.process(
            instruction="Evaluate the refined output. Score and provide your verdict.",
            context=context
        )
        
        parsed_judgment = self.judge.parse_judgment(judgment_msg.content)

        return DebateResult(
            pattern="linear",
            final_output=refined.content,
            judgment=parsed_judgment,
            transcript=self.bus.get_transcript(),
            rounds=1,
            total_tokens=self.bus.total_tokens,
            total_cost=self.bus.total_cost,
        )
