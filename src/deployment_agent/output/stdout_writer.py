from typing import Any

import yaml

from deployment_agent.output.base import BaseOutputHandler


class StdoutWriter(BaseOutputHandler):
    def write(self, manifests: list[dict[str, Any]], names: list[str]) -> None:
        for i, (manifest, name) in enumerate(zip(manifests, names)):
            if i > 0:
                print("---")
            print(f"# {name}.yaml")
            print(yaml.dump(manifest, default_flow_style=False, sort_keys=False))
