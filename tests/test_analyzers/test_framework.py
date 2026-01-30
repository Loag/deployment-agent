import json
from pathlib import Path

from deployment_agent.analyzers.framework import FrameworkAnalyzer
from deployment_agent.models.analysis import AnalysisResult


class TestFrameworkAnalyzer:
    def setup_method(self) -> None:
        self.analyzer = FrameworkAnalyzer()

    def test_detect_django(self, tmp_repo: Path) -> None:
        (tmp_repo / "manage.py").write_text("#!/usr/bin/env python\n")

        result = AnalysisResult(repo_path=tmp_repo, repo_name="test", language="python")
        result = self.analyzer.analyze(result)

        assert result.framework == "django"

    def test_detect_fastapi(self, tmp_repo: Path) -> None:
        (tmp_repo / "main.py").write_text("from fastapi import FastAPI\napp = FastAPI()\n")

        result = AnalysisResult(repo_path=tmp_repo, repo_name="test", language="python")
        result = self.analyzer.analyze(result)

        assert result.framework == "fastapi"

    def test_detect_express(self, tmp_repo: Path) -> None:
        pkg = {"dependencies": {"express": "^4.18"}}
        (tmp_repo / "package.json").write_text(json.dumps(pkg))

        result = AnalysisResult(repo_path=tmp_repo, repo_name="test", language="javascript")
        result = self.analyzer.analyze(result)

        assert result.framework == "express"

    def test_detect_nextjs(self, tmp_repo: Path) -> None:
        pkg = {"dependencies": {"next": "^14.0", "react": "^18.0"}}
        (tmp_repo / "package.json").write_text(json.dumps(pkg))

        result = AnalysisResult(repo_path=tmp_repo, repo_name="test", language="javascript")
        result = self.analyzer.analyze(result)

        assert result.framework == "nextjs"

    def test_no_framework(self, tmp_repo: Path) -> None:
        result = AnalysisResult(repo_path=tmp_repo, repo_name="test", language="python")
        result = self.analyzer.analyze(result)

        assert result.framework == ""
