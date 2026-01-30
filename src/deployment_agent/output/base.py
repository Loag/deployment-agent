from abc import ABC, abstractmethod
from typing import Any


class BaseOutputHandler(ABC):
    @abstractmethod
    def write(self, manifests: list[dict[str, Any]], names: list[str]) -> None:
        """Write the generated manifests."""
