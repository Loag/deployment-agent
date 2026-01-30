import re
from pathlib import Path

from deployment_agent.analyzers.base import BaseAnalyzer
from deployment_agent.models.analysis import AnalysisResult, DockerfileInfo


class DockerfileAnalyzer(BaseAnalyzer):
    def analyze(self, result: AnalysisResult) -> AnalysisResult:
        repo = result.repo_path
        dockerfile_path = self._find_dockerfile(repo)

        if dockerfile_path is None:
            result.dockerfile = DockerfileInfo(exists=False)
            return result

        info = DockerfileInfo(exists=True, path=dockerfile_path)

        try:
            content = dockerfile_path.read_text(errors="ignore")
            info.base_image = self._extract_base_image(content)
            info.exposed_ports = self._extract_exposed_ports(content)
        except (PermissionError, OSError):
            pass

        result.dockerfile = info
        return result

    def _find_dockerfile(self, repo: Path) -> Path | None:
        candidates = ["Dockerfile", "dockerfile", "Containerfile"]
        for name in candidates:
            path = repo / name
            if path.exists():
                return path
        return None

    def _extract_base_image(self, content: str) -> str | None:
        match = re.search(r"^FROM\s+(\S+)", content, re.MULTILINE | re.IGNORECASE)
        if match:
            return match.group(1)
        return None

    def _extract_exposed_ports(self, content: str) -> list[int]:
        ports: list[int] = []
        for match in re.finditer(r"^EXPOSE\s+(.+)$", content, re.MULTILINE | re.IGNORECASE):
            for part in match.group(1).split():
                port_str = part.split("/")[0]
                try:
                    ports.append(int(port_str))
                except ValueError:
                    continue
        return ports
