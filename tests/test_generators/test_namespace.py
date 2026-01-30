from deployment_agent.generators.namespace import NamespaceGenerator
from deployment_agent.models.deployment_spec import DeploymentSpec


class TestNamespaceGenerator:
    def setup_method(self) -> None:
        self.generator = NamespaceGenerator()

    def test_generate(self) -> None:
        spec = DeploymentSpec(
            name="test-app",
            namespace="test-ns",
            image="test-app:latest",
            ports=[8000],
            labels={"app": "test-app"},
        )

        manifest = self.generator.generate(spec)

        assert manifest is not None
        assert manifest["kind"] == "Namespace"
        assert manifest["metadata"]["name"] == "test-ns"

    def test_skip_default_namespace(self) -> None:
        spec = DeploymentSpec(
            name="test-app",
            namespace="default",
            image="test-app:latest",
            ports=[8000],
            labels={"app": "test-app"},
        )

        manifest = self.generator.generate(spec)
        assert manifest is None
