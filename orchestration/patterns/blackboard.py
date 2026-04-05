from orchestration.message_bus import MessageBus
from models.schemas import DebateResult
from communication.message import MessageRole

class BlackboardPattern:
    def __init__(self, agents: dict, message_bus: MessageBus, max_rounds: int = 3):
        self.agents = agents
        self.bus = message_bus
        self.max_rounds = max_rounds

    async def run(self, task: str) -> DebateResult:
        blackboard = ""
        parsed = None
        
        collab_agents = [self.agents["proposer"], self.agents["critic"], self.agents["refiner"]]

        for round_num in range(1, self.max_rounds + 1):
            for agent in collab_agents:
                agent.set_round(round_num)
                context = f"TASK: {task}\n\nCURRENT DOCUMENT:\n{blackboard}\n\nYour role: {agent.identity.role_description}"

                if round_num == 1:
                    instruction = "Add your contribution to the document. Write your section and integrate it with what's already there."
                else:
                    instruction = "Review the entire document. Improve your sections and suggest edits to others' sections. Output the COMPLETE updated document."

                result = await agent.process(instruction=instruction, context=context)
                blackboard = result.content
            
            judge = self.agents["judge"]
            judge.set_round(round_num)
            judgment_msg = await judge.process(
                instruction="Evaluate this collaborative document.",
                context=f"TASK: {task}\n\nFINAL DOCUMENT:\n{blackboard}"
            )
            parsed = judge.parse_judgment(judgment_msg.content)

            if parsed.verdict == "ACCEPT":
                break

        return DebateResult(
            pattern="blackboard",
            final_output=blackboard,
            judgment=parsed,
            transcript=self.bus.get_transcript(),
            rounds=round_num,
            total_tokens=self.bus.total_tokens,
            total_cost=self.bus.total_cost,
        )
