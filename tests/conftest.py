from pathlib import Path

import pytest

from deployment_agent.models.analysis import AnalysisResult, DockerfileInfo
from deployment_agent.models.advice import LLMAdvice, ResourceSpec, HealthCheckSpec, IngressSpec


@pytest.fixture
def tmp_repo(tmp_path: Path) -> Path:
    """Create a minimal temporary repo directory."""
    return tmp_path


@pytest.fixture
def python_repo(tmp_path: Path) -> Path:
    """Create a mock Python/FastAPI repository."""
    (tmp_path / "requirements.txt").write_text("fastapi>=0.100\nuvicorn>=0.20\npydantic>=2.0\n")
    (tmp_path / "main.py").write_text(
        'from fastapi import FastAPI\n\napp = FastAPI()\n\n@app.get("/health")\ndef health():\n    return {"status": "ok"}\n'
    )
    (tmp_path / "Dockerfile").write_text(
        "FROM python:3.12-slim\nWORKDIR /app\nCOPY . .\nRUN pip install -r requirements.txt\nEXPOSE 8000\nCMD [\"uvicorn\", \"main:app\"]\n"
    )
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_main.py").write_text("def test_placeholder():\n    pass\n")
    return tmp_path


@pytest.fixture
def js_repo(tmp_path: Path) -> Path:
    """Create a mock Node.js/Express repository."""
    import json

    pkg = {
        "name": "my-api",
        "dependencies": {"express": "^4.18", "cors": "^2.8"},
        "devDependencies": {"jest": "^29.0"},
        "scripts": {"start": "node index.js", "test": "jest"},
    }
    (tmp_path / "package.json").write_text(json.dumps(pkg))
    (tmp_path / "index.js").write_text(
        'const express = require("express");\nconst app = express();\napp.listen(3000);\n'
    )
    return tmp_path


@pytest.fixture
def sample_analysis(tmp_path: Path) -> AnalysisResult:
    return AnalysisResult(
        repo_path=tmp_path,
        repo_name="test-app",
        language="python",
        framework="fastapi",
        detected_ports=[8000],
        dockerfile=DockerfileInfo(exists=True, base_image="python:3.12-slim", exposed_ports=[8000]),
        dependencies=["fastapi", "uvicorn", "pydantic"],
        has_tests=True,
    )


@pytest.fixture
def sample_advice() -> LLMAdvice:
    return LLMAdvice(
        resources=ResourceSpec(
            cpu_request="100m", cpu_limit="500m",
            memory_request="128Mi", memory_limit="256Mi",
        ),
        health_check=HealthCheckSpec(path="/health", port=8000),
        replicas=2,
    )
