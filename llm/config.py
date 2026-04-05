import os
from typing import Dict, Any

class OrchestratorConfig:
    def __init__(self):
        # Load defaults or from env
        self.proposer_model = os.getenv("PROPOSER_MODEL", "deepseek-chat")
        self.proposer_temperature = float(os.getenv("PROPOSER_TEMPERATURE", "0.8"))
        
        self.critic_model = os.getenv("CRITIC_MODEL", "deepseek-chat")
        self.critic_temperature = float(os.getenv("CRITIC_TEMPERATURE", "0.3"))
        
        self.refiner_model = os.getenv("REFINER_MODEL", "deepseek-chat")
        self.refiner_temperature = float(os.getenv("REFINER_TEMPERATURE", "0.5"))
        
        self.judge_model = os.getenv("JUDGE_MODEL", "deepseek-chat")
        self.judge_temperature = float(os.getenv("JUDGE_TEMPERATURE", "0.2"))
        
        self.max_debate_rounds = int(os.getenv("MAX_DEBATE_ROUNDS", "5"))
        self.quality_threshold = float(os.getenv("QUALITY_THRESHOLD", "8.0"))
        self.per_task_budget = float(os.getenv("PER_TASK_BUDGET", "2.00"))
