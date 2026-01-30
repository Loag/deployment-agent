from pathlib import Path

from deployment_agent.analyzers.dockerfile import DockerfileAnalyzer
from deployment_agent.models.analysis import AnalysisResult


class TestDockerfileAnalyzer:
    def setup_method(self) -> None:
        self.analyzer = DockerfileAnalyzer()

    def test_detect_dockerfile(self, tmp_repo: Path) -> None:
        (tmp_repo / "Dockerfile").write_text(
            "FROM python:3.12-slim\nEXPOSE 8000\nEXPOSE 8443\n"
        )

        result = AnalysisResult(repo_path=tmp_repo, repo_name="test")
        result = self.analyzer.analyze(result)

        assert result.dockerfile.exists is True
        assert result.dockerfile.base_image == "python:3.12-slim"
        assert 8000 in result.dockerfile.exposed_ports
        assert 8443 in result.dockerfile.exposed_ports

    def test_no_dockerfile(self, tmp_repo: Path) -> None:
        result = AnalysisResult(repo_path=tmp_repo, repo_name="test")
        result = self.analyzer.analyze(result)

        assert result.dockerfile.exists is False
