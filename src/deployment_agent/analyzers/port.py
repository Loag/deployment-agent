import re
from pathlib import Path

from deployment_agent.analyzers.base import BaseAnalyzer
from deployment_agent.models.analysis import AnalysisResult

FRAMEWORK_DEFAULT_PORTS: dict[str, int] = {
    "django": 8000,
    "flask": 5000,
    "fastapi": 8000,
    "express": 3000,
    "nextjs": 3000,
    "react": 3000,
    "vue": 3000,
    "angular": 4200,
    "nuxt": 3000,
    "fastify": 3000,
    "gin": 8080,
    "fiber": 3000,
    "echo": 8080,
    "gorilla": 8080,
    "spring-boot": 8080,
    "actix": 8080,
    "axum": 3000,
    "rocket": 8000,
    "warp": 3030,
}

PORT_PATTERNS = [
    re.compile(r"(?:PORT|port)\s*[=:]\s*(\d{2,5})"),
    re.compile(r"\.listen\(\s*(\d{2,5})"),
    re.compile(r":(\d{2,5})"),
    re.compile(r"--port[= ](\d{2,5})"),
    re.compile(r"-p\s+(\d{2,5})"),
    re.compile(r"addr\s*=.*:(\d{2,5})"),
    re.compile(r"bind\([\"'].*:(\d{2,5})[\"']\)"),
]

IGNORED_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "vendor", "target", "dist", "build"}

SCAN_EXTENSIONS = {".py", ".js", ".ts", ".go", ".java", ".rs", ".rb", ".env", ".yaml", ".yml", ".toml", ".json"}


class PortAnalyzer(BaseAnalyzer):
    def analyze(self, result: AnalysisResult) -> AnalysisResult:
        ports = self._scan_for_ports(result.repo_path)

        if not ports and result.framework:
            default = FRAMEWORK_DEFAULT_PORTS.get(result.framework)
            if default:
                ports = [default]

        if not ports:
            ports = [8080]

        result.detected_ports = sorted(set(ports))
        return result

    def _scan_for_ports(self, repo: Path) -> list[int]:
        found: set[int] = set()

        env_file = repo / ".env"
        if env_file.exists():
            self._extract_ports_from_file(env_file, found)

        docker_compose = repo / "docker-compose.yml"
        if docker_compose.exists():
            self._extract_ports_from_file(docker_compose, found)

        for path in self._walk_source_files(repo):
            self._extract_ports_from_file(path, found)
            if len(found) >= 5:
                break

        return [p for p in found if 1024 <= p <= 65535]

    def _extract_ports_from_file(self, path: Path, found: set[int]) -> None:
        try:
            content = path.read_text(errors="ignore")
        except (PermissionError, OSError):
            return

        for pattern in PORT_PATTERNS:
            for match in pattern.finditer(content):
                try:
                    port = int(match.group(1))
                    if 1024 <= port <= 65535:
                        found.add(port)
                except ValueError:
                    continue

    def _walk_source_files(self, root: Path, max_depth: int = 4) -> list[Path]:
        files: list[Path] = []
        self._collect(root, files, depth=0, max_depth=max_depth)
        return files

    def _collect(self, directory: Path, files: list[Path], depth: int, max_depth: int) -> None:
        if depth > max_depth:
            return
        try:
            for entry in directory.iterdir():
                if entry.name.startswith(".") and entry.name != ".env":
                    continue
                if entry.name in IGNORED_DIRS:
                    continue
                if entry.is_dir():
                    self._collect(entry, files, depth + 1, max_depth)
                elif entry.is_file() and entry.suffix.lower() in SCAN_EXTENSIONS:
                    files.append(entry)
        except PermissionError:
            pass
