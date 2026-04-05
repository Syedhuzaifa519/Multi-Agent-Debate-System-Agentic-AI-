from .base_agent import BaseAgent
from models.schemas import JudgmentScore
import re

class Judge(BaseAgent):
    def parse_judgment(self, judgment_text: str) -> JudgmentScore:
        try:
            # simple regex extraction because LLMs might not format perfectly
            correctness = float(re.search(r"correctness=(\d+\.?\d*)", judgment_text).group(1))
            completeness = float(re.search(r"completeness=(\d+\.?\d*)", judgment_text).group(1))
            clarity = float(re.search(r"clarity=(\d+\.?\d*)", judgment_text).group(1))
            quality = float(re.search(r"quality=(\d+\.?\d*)", judgment_text).group(1))
            improvement = float(re.search(r"improvement=(\d+\.?\d*)", judgment_text).group(1))
            average = float(re.search(r"AVERAGE:\s*(\d+\.?\d*)", judgment_text).group(1))
            verdict_match = re.search(r"VERDICT:\s*(ACCEPT|REVISE|REJECT)", judgment_text)
            verdict = verdict_match.group(1) if verdict_match else "REVISE"
            
            reasoning = re.search(r"REASONING:\s*(.*?)(?=REVISION_NOTES|$)", judgment_text, re.DOTALL)
            reasoning_str = reasoning.group(1).strip() if reasoning else ""
            
            notes = re.search(r"REVISION_NOTES:\s*(.*)", judgment_text, re.DOTALL)
            notes_str = notes.group(1).strip() if notes else ""
            
            return JudgmentScore(
                correctness=correctness,
                completeness=completeness,
                clarity=clarity,
                quality=quality,
                improvement=improvement,
                average_score=average,
                verdict=verdict,
                reasoning=reasoning_str,
                revision_notes=notes_str
            )
        except Exception as e:
            # Fallback
            return JudgmentScore(
                correctness=5, completeness=5, clarity=5, quality=5, improvement=5, 
                average_score=5, verdict="REVISE", reasoning="Failed to parse judgment.", revision_notes=str(e)
            )
