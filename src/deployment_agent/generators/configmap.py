from typing import Any

from deployment_agent.generators.base import BaseGenerator
from deployment_agent.models.deployment_spec import DeploymentSpec


class ConfigMapGenerator(BaseGenerator):
    def generate(self, spec: DeploymentSpec) -> dict[str, Any] | None:
        if not spec.env_vars:
            return None

        return {
            "apiVersion": "v1",
            "kind": "ConfigMap",
            "metadata": {
                "name": f"{spec.name}-config",
                "namespace": spec.namespace,
                "labels": spec.labels,
            },
            "data": dict(spec.env_vars),
        }
