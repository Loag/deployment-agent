from abc import ABC, abstractmethod

from deployment_agent.models.analysis import AnalysisResult


class BaseAnalyzer(ABC):
    @abstractmethod
    def analyze(self, result: AnalysisResult) -> AnalysisResult:
        """Analyze the repo and update the result in place."""
