from typing import Any

from deployment_agent.generators.base import BaseGenerator
from deployment_agent.models.deployment_spec import DeploymentSpec


class NamespaceGenerator(BaseGenerator):
    def generate(self, spec: DeploymentSpec) -> dict[str, Any] | None:
        if spec.namespace == "default":
            return None

        return {
            "apiVersion": "v1",
            "kind": "Namespace",
            "metadata": {
                "name": spec.namespace,
                "labels": spec.labels,
            },
        }
