from pathlib import Path

from deployment_agent.analyzers.language import LanguageAnalyzer
from deployment_agent.models.analysis import AnalysisResult


class TestLanguageAnalyzer:
    def setup_method(self) -> None:
        self.analyzer = LanguageAnalyzer()

    def test_detect_python(self, tmp_repo: Path) -> None:
        (tmp_repo / "requirements.txt").write_text("flask\n")
        (tmp_repo / "app.py").write_text("print('hello')\n")

        result = AnalysisResult(repo_path=tmp_repo, repo_name="test")
        result = self.analyzer.analyze(result)

        assert result.language == "python"

    def test_detect_javascript(self, tmp_repo: Path) -> None:
        (tmp_repo / "package.json").write_text("{}")
        (tmp_repo / "index.js").write_text("console.log('hello')\n")

        result = AnalysisResult(repo_path=tmp_repo, repo_name="test")
        result = self.analyzer.analyze(result)

        assert result.language == "javascript"

    def test_detect_go(self, tmp_repo: Path) -> None:
        (tmp_repo / "go.mod").write_text("module example.com/app\n")
        (tmp_repo / "main.go").write_text("package main\n")

        result = AnalysisResult(repo_path=tmp_repo, repo_name="test")
        result = self.analyzer.analyze(result)

        assert result.language == "go"

    def test_empty_repo(self, tmp_repo: Path) -> None:
        result = AnalysisResult(repo_path=tmp_repo, repo_name="test")
        result = self.analyzer.analyze(result)

        assert result.language == ""
