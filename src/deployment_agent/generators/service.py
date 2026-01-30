from typing import Any

from deployment_agent.generators.base import BaseGenerator
from deployment_agent.models.deployment_spec import DeploymentSpec


class ServiceGenerator(BaseGenerator):
    def generate(self, spec: DeploymentSpec) -> dict[str, Any] | None:
        if not spec.ports:
            return None

        return {
            "apiVersion": "v1",
            "kind": "Service",
            "metadata": {
                "name": spec.name,
                "namespace": spec.namespace,
                "labels": spec.labels,
            },
            "spec": {
                "type": "ClusterIP",
                "selector": {"app": spec.name},
                "ports": [
                    {
                        "name": f"http-{port}",
                        "port": port,
                        "targetPort": port,
                        "protocol": "TCP",
                    }
                    for port in spec.ports
                ],
            },
        }
