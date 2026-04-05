from orchestration.message_bus import MessageBus
from models.schemas import DebateResult
from communication.message import MessageRole

class DebatePattern:
    def __init__(self, agents: dict, message_bus: MessageBus, max_rounds: int = 5, quality_threshold: float = 8.0):
        self.agents = agents
        self.bus = message_bus
        self.max_rounds = max_rounds
        self.quality_threshold = quality_threshold

    async def run(self, task: str) -> DebateResult:
        best_output = ""
        best_score = 0.0
        parsed = None

        for round_num in range(1, self.max_rounds + 1):
            for a in self.agents.values():
                a.set_round(round_num)

            if round_num == 1:
                context = f"TASK:\n{task}"
                proposal = await self.agents["proposer"].process(
                    instruction="Create a comprehensive proposal for this task.",
                    context=context
                )
                best_output = proposal.content

                context = self.bus.format_context_for_agent(MessageRole.CRITIC)
                critique = await self.agents["critic"].process(
                    instruction="Review the proposal thoroughly. Find all issues. Be specific.",
                    context=context
                )

                if "devil_advocate" in self.agents:
                    da_context = self.bus.format_context_for_agent(MessageRole.DEVIL_ADVOCATE)
                    await self.agents["devil_advocate"].process(
                        instruction="Challenge the emerging consensus. Argue the opposite position.",
                        context=da_context
                    )

            else:
                context = self.bus.format_context_for_agent(MessageRole.REFINER)
                refinement = await self.agents["refiner"].process(
                    instruction=f"Produce an improved version addressing all feedback from round {round_num - 1}. Output the COMPLETE refined version.",
                    context=context
                )
                best_output = refinement.content

                context = self.bus.format_context_for_agent(MessageRole.CRITIC)
                critique = await self.agents["critic"].process(
                    instruction="Review the refined version. Has it addressed previous issues? Are there new issues?",
                    context=context
                )

            context = self.bus.format_context_for_agent(MessageRole.JUDGE)
            judgment_msg = await self.agents["judge"].process(
                instruction="Evaluate the latest output. Score all dimensions. Provide your verdict: ACCEPT, REVISE, or REJECT.",
                context=context
            )

            parsed = self.agents["judge"].parse_judgment(judgment_msg.content)
            if parsed.average_score > best_score:
                best_score = parsed.average_score

            if parsed.verdict == "ACCEPT" or parsed.average_score >= self.quality_threshold:
                break

            if parsed.verdict == "REJECT" and round_num < self.max_rounds:
                restart_context = f"TASK:\n{task}\n\nPREVIOUS ATTEMPT REJECTED. Judge's notes:\n{parsed.revision_notes}"
                proposal = await self.agents["proposer"].process(
                    instruction="Create a new proposal addressing the judge's feedback.",
                    context=restart_context
                )
                best_output = proposal.content

        return DebateResult(
            pattern="debate",
            final_output=best_output,
            judgment=parsed,
            transcript=self.bus.get_transcript(),
            rounds=round_num,
            total_tokens=self.bus.total_tokens,
            total_cost=self.bus.total_cost,
        )
