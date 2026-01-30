from abc import ABC, abstractmethod
from typing import Any

from deployment_agent.models.deployment_spec import DeploymentSpec


class BaseGenerator(ABC):
    @abstractmethod
    def generate(self, spec: DeploymentSpec) -> dict[str, Any] | None:
        """Generate a K8s manifest dict, or None to skip."""
