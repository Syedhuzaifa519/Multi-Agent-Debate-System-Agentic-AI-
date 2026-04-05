from typing import List, Optional
from communication.message import AgentMessage, MessageRole, MessageType

class MessageBus:
    def __init__(self):
        self.messages: List[AgentMessage] = []
        self.total_tokens: int = 0
        self.total_cost: float = 0.0

    def post(self, message: AgentMessage) -> None:
        self.messages.append(message)
        self.total_tokens += message.token_count
        self.total_cost += message.cost

    def get_messages_for(self, agent_role: str,
                         round_number: Optional[int] = None,
                         message_types: Optional[List[MessageType]] = None,
                         max_messages: Optional[int] = None) -> List[AgentMessage]:
        filtered = []
        for msg in self.messages:
            if msg.receiver == "all" or msg.receiver == agent_role or msg.sender == agent_role:
                if round_number is None or msg.round_number == round_number:
                    if message_types is None or msg.message_type in message_types:
                        filtered.append(msg)
        if max_messages:
            return filtered[-max_messages:]
        return filtered

    def get_transcript(self) -> List[AgentMessage]:
        return list(self.messages)

    def get_latest_by_type(self, message_type: MessageType) -> Optional[AgentMessage]:
        for msg in reversed(self.messages):
            if msg.message_type == message_type:
                return msg
        return None

    def get_round_messages(self, round_number: int) -> List[AgentMessage]:
        return [msg for msg in self.messages if msg.round_number == round_number]

    def format_context_for_agent(self, agent_role: str, max_tokens: int = 8000) -> str:
        # Simplistic formatting: get all relevant messages and format them
        # In a real app, we'd estimate tokens and summarize older messages
        messages = self.get_messages_for(agent_role)
        if not messages:
            return "No previous context."
            
        context_parts = []
        for m in messages:
            sender_val = m.sender.value if hasattr(m.sender, 'value') else m.sender
            type_val = m.message_type.value if hasattr(m.message_type, 'value') else m.message_type
            context_parts.append(f"--- Round {m.round_number} | From: {sender_val} | Type: {type_val} ---\n{m.content}\n")
            
        return "\n".join(context_parts)
