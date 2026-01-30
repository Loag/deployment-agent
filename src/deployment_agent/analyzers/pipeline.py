from deployment_agent.analyzers.base import BaseAnalyzer
from deployment_agent.models.analysis import AnalysisResult


class AnalyzerPipeline:
    def __init__(self, analyzers: list[BaseAnalyzer]) -> None:
        self._analyzers = analyzers

    def run(self, result: AnalysisResult) -> AnalysisResult:
        for analyzer in self._analyzers:
            result = analyzer.analyze(result)
        return result
