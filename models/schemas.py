from pydantic import BaseModel, Field
from typing import List, Literal, Optional, Any
from datetime import datetime

class JudgmentScore(BaseModel):
    correctness: float = Field(ge=1, le=10)
    completeness: float = Field(ge=1, le=10)
    clarity: float = Field(ge=1, le=10)
    quality: float = Field(ge=1, le=10)
    improvement: float = Field(ge=1, le=10)
    average_score: float = Field(ge=1, le=10)
    verdict: Literal["ACCEPT", "REVISE", "REJECT"]
    reasoning: str
    revision_notes: Optional[str] = None

class LLMUsage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    estimated_cost: float = 0.0
    
class LLMResponse(BaseModel):
    text: str
    usage: LLMUsage
    model: str

class DebateResult(BaseModel):
    pattern: str
    final_output: str
    judgment: JudgmentScore
    transcript: List[Any]  # Will be List[AgentMessage]
    rounds: int
    total_tokens: int
    total_cost: float
    agent_configs: Optional[dict] = None
    
class AgentIdentity(BaseModel):
    name: str
    expertise: str
    role_description: str
    goal: str
    personality: str
    special_instructions: str = ""
    temperature: float = 0.7
    model: str = "deepseek-chat"
    
class LLMConfig(BaseModel):
    model: str = "deepseek-chat"
    temperature: float = 0.7
    max_tokens: int = 4096
    provider: Literal["deepseek", "openai"] = "deepseek"

class Subtask(BaseModel):
    id: int
    description: str
    assigned_to: str
