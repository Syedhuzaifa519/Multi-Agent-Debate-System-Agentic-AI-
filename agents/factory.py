from orchestration.message_bus import MessageBus
from llm.prompts import (PROPOSER_IDENTITY, CRITIC_IDENTITY, REFINER_IDENTITY, 
                       JUDGE_IDENTITY, DEVIL_ADVOCATE_IDENTITY, MANAGER_IDENTITY)
from models.schemas import LLMConfig
from .base_agent import BaseAgent
from .proposer import Proposer
from .critic import Critic
from .refiner import Refiner
from .judge import Judge
from .devil_advocate import DevilAdvocate
from communication.message import MessageRole

class AgentFactory:
    @staticmethod
    def create_agents(bus: MessageBus, config) -> dict:
        proposer_config = LLMConfig(model=config.proposer_model, temperature=config.proposer_temperature)
        critic_config = LLMConfig(model=config.critic_model, temperature=config.critic_temperature)
        refiner_config = LLMConfig(model=config.refiner_model, temperature=config.refiner_temperature)
        judge_config = LLMConfig(model=config.judge_model, temperature=config.judge_temperature)
        
        agents = {
            "proposer": Proposer(MessageRole.PROPOSER, PROPOSER_IDENTITY, proposer_config, bus),
            "critic": Critic(MessageRole.CRITIC, CRITIC_IDENTITY, critic_config, bus),
            "refiner": Refiner(MessageRole.REFINER, REFINER_IDENTITY, refiner_config, bus),
            "judge": Judge(MessageRole.JUDGE, JUDGE_IDENTITY, judge_config, bus),
            "devil_advocate": DevilAdvocate(MessageRole.DEVIL_ADVOCATE, DEVIL_ADVOCATE_IDENTITY, critic_config, bus),
            "manager": BaseAgent(MessageRole.MANAGER, MANAGER_IDENTITY, proposer_config, bus)
        }
        return agents
