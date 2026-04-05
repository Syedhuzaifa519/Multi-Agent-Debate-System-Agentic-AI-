from models.schemas import AgentIdentity, LLMConfig
from llm.client import LLMClient
from orchestration.message_bus import MessageBus
from communication.message import MessageRole, MessageType, AgentMessage
import json

class BaseAgent:
    def __init__(self, role: MessageRole, identity: AgentIdentity, llm_config: LLMConfig, message_bus: MessageBus):
        self.role = role
        self.identity = identity
        self.llm = LLMClient(
            model=llm_config.model,
            temperature=llm_config.temperature,
            max_tokens=llm_config.max_tokens
        )
        self.bus = message_bus
        self._current_round_num = 0

    def set_round(self, round_num: int):
        self._current_round_num = round_num

    def _current_round(self) -> int:
        return self._current_round_num

    def build_system_prompt(self) -> str:
        return f"""You are {self.identity.name}, a {self.identity.expertise}.

ROLE: {self.identity.role_description}
GOAL: {self.identity.goal}
PERSONALITY: {self.identity.personality}

COMMUNICATION RULES:
1. Be direct and specific. Vague feedback is useless.
2. Reference specific parts of other agents' messages when responding.
3. If you disagree, explain WHY with concrete reasoning.
4. If you agree, add something new - don't just echo.
5. Stay in character. Your perspective is valuable BECAUSE it's different.
6. {self.identity.special_instructions}
"""

    def _infer_message_type(self, instruction: str) -> MessageType:
        instruction_lower = instruction.lower()
        if "propose" in instruction_lower or "draft" in instruction_lower:
            return MessageType.PROPOSAL
        if "critique" in instruction_lower or "review" in instruction_lower or "issue" in instruction_lower:
            return MessageType.CRITIQUE
        if "refine" in instruction_lower or "improve" in instruction_lower:
            return MessageType.REFINEMENT
        if "evaluate" in instruction_lower or "score" in instruction_lower or "verdict" in instruction_lower:
            return MessageType.JUDGMENT
        if "decompose" in instruction_lower or "subtask" in instruction_lower:
            return MessageType.DECOMPOSITION
        if "synthesize" in instruction_lower:
            return MessageType.SYNTHESIS
        if "challenge" in instruction_lower or "opposite" in instruction_lower:
            return MessageType.COUNTER_ARGUMENT
        return MessageType.FINAL_OUTPUT

    async def process(self, instruction: str, context: str) -> AgentMessage:
        system = self.build_system_prompt()
        messages = [
            {"role": "user", "content": f"DEBATE CONTEXT:\n{context}\n\nINSTRUCTION:\n{instruction}"}
        ]

        response = await self.llm.chat(system=system, messages=messages)

        m_type = self._infer_message_type(instruction)

        message = AgentMessage(
            sender=self.role,
            receiver="all",
            message_type=m_type,
            content=response.text,
            round_number=self._current_round(),
            token_count=response.usage.total_tokens,
            cost=response.usage.estimated_cost,
        )

        self.bus.post(message)
        return message
