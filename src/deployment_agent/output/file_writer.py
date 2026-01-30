from pathlib import Path
from typing import Any

import yaml

from deployment_agent.output.base import BaseOutputHandler


class FileWriter(BaseOutputHandler):
    def __init__(self, output_dir: Path) -> None:
        self._output_dir = output_dir

    def write(self, manifests: list[dict[str, Any]], names: list[str]) -> None:
        self._output_dir.mkdir(parents=True, exist_ok=True)

        for manifest, name in zip(manifests, names):
            filename = f"{name}.yaml"
            path = self._output_dir / filename
            with open(path, "w") as f:
                yaml.dump(manifest, f, default_flow_style=False, sort_keys=False)
