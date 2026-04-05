import json
from enum import Enum
from pydantic import BaseModel, Field
from typing import Literal, List, Optional
from uuid import uuid4
from datetime import datetime

class MessageRole(str, Enum):
    PROPOSER = "proposer"
    CRITIC = "critic"
    REFINER = "refiner"
    JUDGE = "judge"
    RESEARCHER = "researcher"
    DEVIL_ADVOCATE = "devil_advocate"
    MANAGER = "manager"
    WORKER = "worker"
    ORCHESTRATOR = "orchestrator"
    USER = "user"

class MessageType(str, Enum):
    TASK = "task"
    PROPOSAL = "proposal"
    CRITIQUE = "critique"
    RESPONSE = "response"
    REFINEMENT = "refinement"
    JUDGMENT = "judgment"
    QUESTION = "question"
    EVIDENCE = "evidence"
    COUNTER_ARGUMENT = "counter_argument"
    SYNTHESIS = "synthesis"
    INSTRUCTION = "instruction"
    FINAL_OUTPUT = "final_output"
    DECOMPOSITION = "decomposition"

class AgentMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4())[:8])
    sender: MessageRole | str
    receiver: MessageRole | str | Literal["all"]
    message_type: MessageType
    content: str
    round_number: int
    references: List[str] = []
    metadata: dict = {}
    token_count: int = 0
    cost: float = 0.0
    timestamp: datetime = Field(default_factory=datetime.now)

    def summary(self, max_length: int = 200) -> str:
        content_preview = self.content.replace('\n', ' ')
        if len(content_preview) > max_length:
            content_preview = content_preview[:max_length] + "..."
        sender_val = self.sender.value if isinstance(self.sender, MessageRole) else self.sender
        receiver_val = self.receiver.value if isinstance(self.receiver, MessageRole) else self.receiver
        type_val = self.message_type.value if isinstance(self.message_type, MessageType) else self.message_type
        return f"[{sender_val}->{receiver_val}][{type_val}] {content_preview}"
