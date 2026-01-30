from pathlib import Path

from deployment_agent.analyzers.port import PortAnalyzer
from deployment_agent.models.analysis import AnalysisResult


class TestPortAnalyzer:
    def setup_method(self) -> None:
        self.analyzer = PortAnalyzer()

    def test_detect_port_from_code(self, tmp_repo: Path) -> None:
        (tmp_repo / "main.py").write_text("PORT = 8000\n")

        result = AnalysisResult(repo_path=tmp_repo, repo_name="test", language="python")
        result = self.analyzer.analyze(result)

        assert 8000 in result.detected_ports

    def test_detect_port_from_listen(self, tmp_repo: Path) -> None:
        (tmp_repo / "index.js").write_text("app.listen(3000)\n")

        result = AnalysisResult(repo_path=tmp_repo, repo_name="test", language="javascript")
        result = self.analyzer.analyze(result)

        assert 3000 in result.detected_ports

    def test_fallback_to_framework_default(self, tmp_repo: Path) -> None:
        result = AnalysisResult(repo_path=tmp_repo, repo_name="test", framework="express")
        result = self.analyzer.analyze(result)

        assert 3000 in result.detected_ports

    def test_fallback_to_8080(self, tmp_repo: Path) -> None:
        result = AnalysisResult(repo_path=tmp_repo, repo_name="test")
        result = self.analyzer.analyze(result)

        assert 8080 in result.detected_ports
