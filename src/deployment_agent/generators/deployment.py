from typing import Any

from deployment_agent.generators.base import BaseGenerator
from deployment_agent.models.deployment_spec import DeploymentSpec


class DeploymentGenerator(BaseGenerator):
    def generate(self, spec: DeploymentSpec) -> dict[str, Any] | None:
        container: dict[str, Any] = {
            "name": spec.name,
            "image": spec.image,
            "ports": [{"containerPort": p} for p in spec.ports],
            "resources": {
                "requests": {
                    "cpu": spec.resources.cpu_request,
                    "memory": spec.resources.memory_request,
                },
                "limits": {
                    "cpu": spec.resources.cpu_limit,
                    "memory": spec.resources.memory_limit,
                },
            },
        }

        # Liveness and readiness probes
        probe = {
            "httpGet": {
                "path": spec.health_check.path,
                "port": spec.health_check.port,
            },
            "initialDelaySeconds": spec.health_check.initial_delay_seconds,
            "periodSeconds": spec.health_check.period_seconds,
        }
        container["livenessProbe"] = probe
        container["readinessProbe"] = probe

        # Environment variables
        if spec.env_vars:
            container["env"] = [
                {"name": k, "value": v} for k, v in spec.env_vars.items()
            ]

        return {
            "apiVersion": "apps/v1",
            "kind": "Deployment",
            "metadata": {
                "name": spec.name,
                "namespace": spec.namespace,
                "labels": spec.labels,
            },
            "spec": {
                "replicas": spec.replicas,
                "selector": {
                    "matchLabels": {"app": spec.name},
                },
                "template": {
                    "metadata": {
                        "labels": {"app": spec.name},
                    },
                    "spec": {
                        "containers": [container],
                    },
                },
            },
        }
