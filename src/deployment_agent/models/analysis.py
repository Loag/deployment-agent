from pathlib import Path

from pydantic import BaseModel, Field


class DockerfileInfo(BaseModel):
    exists: bool = False
    path: Path | None = None
    base_image: str | None = None
    exposed_ports: list[int] = Field(default_factory=list)


class AnalysisResult(BaseModel):
    repo_path: Path
    repo_name: str = ""
    language: str = ""
    language_version: str | None = None
    framework: str = ""
    detected_ports: list[int] = Field(default_factory=list)
    entry_point: str | None = None
    dockerfile: DockerfileInfo = Field(default_factory=DockerfileInfo)
    dependencies: list[str] = Field(default_factory=list)
    has_tests: bool = False
    env_vars: list[str] = Field(default_factory=list)
    build_command: str | None = None
    start_command: str | None = None
