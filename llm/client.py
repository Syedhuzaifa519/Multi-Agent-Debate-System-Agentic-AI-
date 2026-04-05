import os
from typing import List, Dict
from openai import AsyncOpenAI

from models.schemas import LLMResponse, LLMUsage

class LLMClient:
    """Async LLM client using OpenAI SDK configured for DeepSeek"""
    
    def __init__(self, model: str, temperature: float = 0.7, max_tokens: int = 4096):
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        # We exclusively use DeepSeek via the OpenAI client
        self.provider = "deepseek"
        api_key = os.getenv("DEEPSEEK_API_KEY") or os.getenv("deepseak_API_KEY") or os.getenv("DEEPSEAK_API_KEY") or os.getenv("OPENAI_API_KEY")
            
        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com/v1"
        )
            
    async def chat(self, system: str, messages: List[Dict[str, str]]) -> LLMResponse:
        return await self._deepseek_chat(system, messages)
            
    async def _deepseek_chat(self, system: str, messages: List[Dict[str, str]]) -> LLMResponse:
        try:
            oai_messages = [{"role": "system", "content": system}] + messages
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=oai_messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            # Simple cost estimation for deepseek-chat: ~ $0.14 input / $0.28 output per 1M (Cached is cheaper)
            in_price = 0.14 / 1_000_000 
            out_price = 0.28 / 1_000_000
            
            prompt_tokens = response.usage.prompt_tokens
            comp_tokens = response.usage.completion_tokens
            estimated_cost = (prompt_tokens * in_price) + (comp_tokens * out_price)
            
            usage = LLMUsage(
                prompt_tokens=prompt_tokens,
                completion_tokens=comp_tokens,
                total_tokens=prompt_tokens + comp_tokens,
                estimated_cost=estimated_cost
            )
            
            return LLMResponse(text=response.choices[0].message.content, usage=usage, model=self.model)
        except Exception as e:
            print(f"DeepSeek API Error: {e}")
            raise
