from pathlib import Path

from deployment_agent.analyzers.pipeline import AnalyzerPipeline
from deployment_agent.analyzers.language import LanguageAnalyzer
from deployment_agent.analyzers.framework import FrameworkAnalyzer
from deployment_agent.analyzers.port import PortAnalyzer
from deployment_agent.analyzers.dockerfile import DockerfileAnalyzer
from deployment_agent.analyzers.dependency import DependencyAnalyzer
from deployment_agent.models.analysis import AnalysisResult


class TestAnalyzerPipeline:
    def test_full_pipeline(self, python_repo: Path) -> None:
        pipeline = AnalyzerPipeline([
            LanguageAnalyzer(),
            FrameworkAnalyzer(),
            PortAnalyzer(),
            DockerfileAnalyzer(),
            DependencyAnalyzer(),
        ])

        result = pipeline.run(AnalysisResult(repo_path=python_repo, repo_name="test-app"))

        assert result.language == "python"
        assert result.framework == "fastapi"
        assert result.dockerfile.exists is True
        assert len(result.dependencies) > 0
        assert result.has_tests is True
