import json

import anthropic

from deployment_agent.advisors.base import BaseAdvisor
from deployment_agent.advisors.default_advisor import DefaultAdvisor
from deployment_agent.models.analysis import AnalysisResult
from deployment_agent.models.advice import LLMAdvice

SYSTEM_PROMPT = """\
You are a Kubernetes deployment expert. Given an analysis of a code repository, \
provide deployment recommendations as JSON.

Respond with ONLY valid JSON matching this schema:
{
  "resources": {
    "cpu_request": "string (e.g. '100m')",
    "cpu_limit": "string (e.g. '500m')",
    "memory_request": "string (e.g. '128Mi')",
    "memory_limit": "string (e.g. '256Mi')"
  },
  "health_check": {
    "path": "string (e.g. '/health')",
    "port": "integer",
    "initial_delay_seconds": "integer",
    "period_seconds": "integer"
  },
  "env_vars": {"KEY": "value"},
  "replicas": "integer",
  "ingress": {
    "enabled": "boolean",
    "host": "string",
    "tls": "boolean"
  },
  "considerations": ["list of strings with notes/warnings"]
}
"""


class LLMAdvisor(BaseAdvisor):
    def __init__(self, client: anthropic.Anthropic, model: str = "claude-sonnet-4-20250514") -> None:
        self._client = client
        self._model = model
        self._fallback = DefaultAdvisor()

    def advise(self, analysis: AnalysisResult) -> LLMAdvice:
        prompt = self._build_prompt(analysis)

        try:
            response = self._client.messages.create(
                model=self._model,
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": prompt}],
            )

            text = response.content[0].text
            data = json.loads(text)
            return LLMAdvice.model_validate(data)

        except (anthropic.APIError, json.JSONDecodeError, Exception):
            return self._fallback.advise(analysis)

    def _build_prompt(self, analysis: AnalysisResult) -> str:
        parts = [
            f"Repository: {analysis.repo_name}",
            f"Language: {analysis.language}",
            f"Framework: {analysis.framework or 'unknown'}",
            f"Detected ports: {analysis.detected_ports}",
            f"Has Dockerfile: {analysis.dockerfile.exists}",
            f"Dependencies: {', '.join(analysis.dependencies[:20])}",
            f"Has tests: {analysis.has_tests}",
        ]
        if analysis.dockerfile.exists and analysis.dockerfile.base_image:
            parts.append(f"Docker base image: {analysis.dockerfile.base_image}")
        if analysis.entry_point:
            parts.append(f"Entry point: {analysis.entry_point}")

        return "\n".join(parts)
