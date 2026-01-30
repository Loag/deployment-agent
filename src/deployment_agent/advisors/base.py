from abc import ABC, abstractmethod

from deployment_agent.models.analysis import AnalysisResult
from deployment_agent.models.advice import LLMAdvice


class BaseAdvisor(ABC):
    @abstractmethod
    def advise(self, analysis: AnalysisResult) -> LLMAdvice:
        """Provide deployment advice based on the analysis."""
