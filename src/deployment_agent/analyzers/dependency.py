import json
import re
from pathlib import Path

from deployment_agent.analyzers.base import BaseAnalyzer
from deployment_agent.models.analysis import AnalysisResult


class DependencyAnalyzer(BaseAnalyzer):
    def analyze(self, result: AnalysisResult) -> AnalysisResult:
        repo = result.repo_path
        language = result.language

        parsers: dict[str, callable] = {
            "python": self._parse_python_deps,
            "javascript": self._parse_js_deps,
            "typescript": self._parse_js_deps,
            "go": self._parse_go_deps,
            "rust": self._parse_rust_deps,
            "java": self._parse_java_deps,
        }

        parser = parsers.get(language)
        if parser:
            deps = parser(repo)
            result.dependencies = deps

        # Detect test presence
        result.has_tests = self._detect_tests(repo, language)

        return result

    def _parse_python_deps(self, repo: Path) -> list[str]:
        deps: list[str] = []

        req_file = repo / "requirements.txt"
        if req_file.exists():
            try:
                for line in req_file.read_text().splitlines():
                    line = line.strip()
                    if line and not line.startswith("#") and not line.startswith("-"):
                        name = re.split(r"[>=<!\[]", line)[0].strip()
                        if name:
                            deps.append(name)
            except OSError:
                pass

        pyproject = repo / "pyproject.toml"
        if pyproject.exists():
            try:
                content = pyproject.read_text()
                # Simple TOML parsing for dependencies array
                in_deps = False
                for line in content.splitlines():
                    if re.match(r"\s*dependencies\s*=\s*\[", line):
                        in_deps = True
                        continue
                    if in_deps:
                        if "]" in line:
                            in_deps = False
                            continue
                        match = re.search(r'"([^"]+)"', line)
                        if match:
                            name = re.split(r"[>=<!\[]", match.group(1))[0].strip()
                            if name:
                                deps.append(name)
            except OSError:
                pass

        return deps

    def _parse_js_deps(self, repo: Path) -> list[str]:
        pkg_path = repo / "package.json"
        if not pkg_path.exists():
            return []

        try:
            pkg = json.loads(pkg_path.read_text())
        except (json.JSONDecodeError, OSError):
            return []

        return list(pkg.get("dependencies", {}).keys())

    def _parse_go_deps(self, repo: Path) -> list[str]:
        go_mod = repo / "go.mod"
        if not go_mod.exists():
            return []

        deps: list[str] = []
        try:
            in_require = False
            for line in go_mod.read_text().splitlines():
                line = line.strip()
                if line.startswith("require ("):
                    in_require = True
                    continue
                if in_require:
                    if line == ")":
                        in_require = False
                        continue
                    parts = line.split()
                    if parts:
                        deps.append(parts[0])
                elif line.startswith("require "):
                    parts = line.split()
                    if len(parts) >= 2:
                        deps.append(parts[1])
        except OSError:
            pass

        return deps

    def _parse_rust_deps(self, repo: Path) -> list[str]:
        cargo = repo / "Cargo.toml"
        if not cargo.exists():
            return []

        deps: list[str] = []
        try:
            in_deps = False
            for line in cargo.read_text().splitlines():
                line = line.strip()
                if re.match(r"\[dependencies\]", line):
                    in_deps = True
                    continue
                if in_deps:
                    if line.startswith("["):
                        break
                    match = re.match(r"(\w[\w-]*)\s*=", line)
                    if match:
                        deps.append(match.group(1))
        except OSError:
            pass

        return deps

    def _parse_java_deps(self, repo: Path) -> list[str]:
        pom = repo / "pom.xml"
        if not pom.exists():
            return []

        deps: list[str] = []
        try:
            content = pom.read_text()
            for match in re.finditer(r"<artifactId>([^<]+)</artifactId>", content):
                deps.append(match.group(1))
        except OSError:
            pass

        return deps

    def _detect_tests(self, repo: Path, language: str) -> bool:
        test_indicators: list[Path] = []

        if language in ("python",):
            test_indicators = [
                repo / "tests",
                repo / "test",
                repo / "pytest.ini",
                repo / "setup.cfg",
            ]
        elif language in ("javascript", "typescript"):
            test_indicators = [
                repo / "__tests__",
                repo / "tests",
                repo / "test",
                repo / "jest.config.js",
                repo / "jest.config.ts",
            ]
        elif language == "go":
            # Go tests are *_test.go files
            return any(repo.rglob("*_test.go"))
        elif language == "rust":
            test_indicators = [repo / "tests"]
        elif language == "java":
            test_indicators = [repo / "src" / "test"]

        return any(p.exists() for p in test_indicators)
