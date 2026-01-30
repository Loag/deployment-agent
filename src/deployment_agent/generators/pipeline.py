from typing import Any

from deployment_agent.generators.base import BaseGenerator
from deployment_agent.models.deployment_spec import DeploymentSpec


class GeneratorPipeline:
    def __init__(self, generators: list[BaseGenerator]) -> None:
        self._generators = generators

    def run(self, spec: DeploymentSpec) -> list[dict[str, Any]]:
        manifests: list[dict[str, Any]] = []
        for generator in self._generators:
            manifest = generator.generate(spec)
            if manifest is not None:
                manifests.append(manifest)
        return manifests
