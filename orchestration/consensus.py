from typing import List
from communication.message import AgentMessage
from models.schemas import JudgmentScore
from enum import Enum

class ConsensusStatus(Enum):
    CONVERGING = "converging"
    CONVERGED = "converged"
    DIVERGING = "diverging"
    STUCK = "stuck"

class ConsensusDetector:
    def analyze(self, transcript: List[AgentMessage], judgments: List[JudgmentScore]) -> ConsensusStatus:
        if not judgments:
            return ConsensusStatus.CONVERGING
            
        latest_judgment = judgments[-1]
        if latest_judgment.verdict == "ACCEPT":
            return ConsensusStatus.CONVERGED
            
        if len(judgments) >= 3:
            scores = [j.average_score for j in judgments[-3:]]
            if scores[2] <= scores[1] <= scores[0]:
                return ConsensusStatus.DIVERGING
            if scores[2] == scores[1] == scores[0]:
                return ConsensusStatus.STUCK
                
        return ConsensusStatus.CONVERGING
