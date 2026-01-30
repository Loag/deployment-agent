from collections import Counter
from pathlib import Path

from deployment_agent.analyzers.base import BaseAnalyzer
from deployment_agent.models.analysis import AnalysisResult

EXTENSION_MAP: dict[str, str] = {
    ".py": "python",
    ".js": "javascript",
    ".ts": "typescript",
    ".jsx": "javascript",
    ".tsx": "typescript",
    ".go": "go",
    ".java": "java",
    ".rs": "rust",
    ".rb": "ruby",
    ".php": "php",
    ".cs": "csharp",
}

LOCK_FILE_MAP: dict[str, str] = {
    "requirements.txt": "python",
    "Pipfile.lock": "python",
    "poetry.lock": "python",
    "uv.lock": "python",
    "pyproject.toml": "python",
    "package-lock.json": "javascript",
    "yarn.lock": "javascript",
    "pnpm-lock.yaml": "javascript",
    "go.sum": "go",
    "go.mod": "go",
    "Cargo.lock": "rust",
    "Gemfile.lock": "ruby",
    "composer.lock": "php",
}

IGNORED_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "vendor", "target", "dist", "build"}


class LanguageAnalyzer(BaseAnalyzer):
    def analyze(self, result: AnalysisResult) -> AnalysisResult:
        repo = result.repo_path
        counts: Counter[str] = Counter()

        # Check lock files first — strong signal
        for filename, lang in LOCK_FILE_MAP.items():
            if (repo / filename).exists():
                counts[lang] += 50

        # Count source file extensions
        for path in self._walk_source_files(repo):
            ext = path.suffix.lower()
            lang = EXTENSION_MAP.get(ext)
            if lang:
                counts[lang] += 1

        if counts:
            language = counts.most_common(1)[0][0]
            result.language = language

        return result

    def _walk_source_files(self, root: Path, max_depth: int = 5) -> list[Path]:
        files: list[Path] = []
        self._collect(root, files, depth=0, max_depth=max_depth)
        return files

    def _collect(self, directory: Path, files: list[Path], depth: int, max_depth: int) -> None:
        if depth > max_depth:
            return
        try:
            for entry in directory.iterdir():
                if entry.name.startswith(".") or entry.name in IGNORED_DIRS:
                    continue
                if entry.is_dir():
                    self._collect(entry, files, depth + 1, max_depth)
                elif entry.is_file():
                    files.append(entry)
        except PermissionError:
            pass
