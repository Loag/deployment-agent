from typing import Any

from deployment_agent.generators.base import BaseGenerator
from deployment_agent.models.deployment_spec import DeploymentSpec


class IngressGenerator(BaseGenerator):
    def generate(self, spec: DeploymentSpec) -> dict[str, Any] | None:
        if not spec.ingress.enabled or not spec.ingress.host:
            return None

        port = spec.ports[0] if spec.ports else 8080

        ingress: dict[str, Any] = {
            "apiVersion": "networking.k8s.io/v1",
            "kind": "Ingress",
            "metadata": {
                "name": spec.name,
                "namespace": spec.namespace,
                "labels": spec.labels,
                "annotations": {
                    "nginx.ingress.kubernetes.io/rewrite-target": "/",
                },
            },
            "spec": {
                "ingressClassName": "nginx",
                "rules": [
                    {
                        "host": spec.ingress.host,
                        "http": {
                            "paths": [
                                {
                                    "path": "/",
                                    "pathType": "Prefix",
                                    "backend": {
                                        "service": {
                                            "name": spec.name,
                                            "port": {"number": port},
                                        }
                                    },
                                }
                            ]
                        },
                    }
                ],
            },
        }

        if spec.ingress.tls:
            ingress["spec"]["tls"] = [
                {
                    "hosts": [spec.ingress.host],
                    "secretName": f"{spec.name}-tls",
                }
            ]

        return ingress
