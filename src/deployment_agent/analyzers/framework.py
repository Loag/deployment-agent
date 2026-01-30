import json
import re
from pathlib import Path

from deployment_agent.analyzers.base import BaseAnalyzer
from deployment_agent.models.analysis import AnalysisResult


class FrameworkAnalyzer(BaseAnalyzer):
    def analyze(self, result: AnalysisResult) -> AnalysisResult:
        repo = result.repo_path
        language = result.language

        detectors: dict[str, callable] = {
            "python": self._detect_python_framework,
            "javascript": self._detect_js_framework,
            "typescript": self._detect_js_framework,
            "go": self._detect_go_framework,
            "rust": self._detect_rust_framework,
            "java": self._detect_java_framework,
        }

        detector = detectors.get(language)
        if detector:
            framework = detector(repo)
            if framework:
                result.framework = framework

        return result

    def _detect_python_framework(self, repo: Path) -> str:
        if (repo / "manage.py").exists():
            return "django"

        source_files = list(repo.rglob("*.py"))[:100]
        for f in source_files:
            try:
                content = f.read_text(errors="ignore")
                if re.search(r"from\s+fastapi|import\s+fastapi|FastAPI\(\)", content):
                    return "fastapi"
                if re.search(r"from\s+flask|import\s+flask|Flask\(__name__\)", content):
                    return "flask"
            except (PermissionError, OSError):
                continue

        return ""

    def _detect_js_framework(self, repo: Path) -> str:
        pkg_path = repo / "package.json"
        if not pkg_path.exists():
            return ""

        try:
            pkg = json.loads(pkg_path.read_text())
        except (json.JSONDecodeError, OSError):
            return ""

        deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}

        if "next" in deps:
            return "nextjs"
        if "express" in deps:
            return "express"
        if "fastify" in deps:
            return "fastify"
        if "react" in deps:
            return "react"
        if "vue" in deps:
            return "vue"
        if "@angular/core" in deps:
            return "angular"
        if "nuxt" in deps:
            return "nuxt"

        return ""

    def _detect_go_framework(self, repo: Path) -> str:
        go_mod = repo / "go.mod"
        if not go_mod.exists():
            return ""
        try:
            content = go_mod.read_text()
            if "github.com/gin-gonic/gin" in content:
                return "gin"
            if "github.com/gofiber/fiber" in content:
                return "fiber"
            if "github.com/labstack/echo" in content:
                return "echo"
            if "github.com/gorilla/mux" in content:
                return "gorilla"
        except OSError:
            pass
        return ""

    def _detect_rust_framework(self, repo: Path) -> str:
        cargo = repo / "Cargo.toml"
        if not cargo.exists():
            return ""
        try:
            content = cargo.read_text()
            if "actix-web" in content:
                return "actix"
            if "axum" in content:
                return "axum"
            if "rocket" in content:
                return "rocket"
            if "warp" in content:
                return "warp"
        except OSError:
            pass
        return ""

    def _detect_java_framework(self, repo: Path) -> str:
        pom = repo / "pom.xml"
        if pom.exists():
            try:
                content = pom.read_text()
                if "spring-boot" in content:
                    return "spring-boot"
            except OSError:
                pass

        gradle = repo / "build.gradle"
        if gradle.exists():
            try:
                content = gradle.read_text()
                if "spring-boot" in content or "org.springframework.boot" in content:
                    return "spring-boot"
            except OSError:
                pass

        return ""
