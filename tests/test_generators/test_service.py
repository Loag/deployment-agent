from deployment_agent.generators.service import ServiceGenerator
from deployment_agent.models.deployment_spec import DeploymentSpec


class TestServiceGenerator:
    def setup_method(self) -> None:
        self.generator = ServiceGenerator()

    def test_generate(self) -> None:
        spec = DeploymentSpec(
            name="test-app",
            namespace="test-ns",
            image="test-app:latest",
            ports=[8000, 8443],
            labels={"app": "test-app"},
        )

        manifest = self.generator.generate(spec)

        assert manifest is not None
        assert manifest["kind"] == "Service"
        assert manifest["spec"]["type"] == "ClusterIP"
        assert len(manifest["spec"]["ports"]) == 2

    def test_skip_when_no_ports(self) -> None:
        spec = DeploymentSpec(
            name="test-app",
            namespace="default",
            image="test-app:latest",
            ports=[],
            labels={"app": "test-app"},
        )

        manifest = self.generator.generate(spec)
        assert manifest is None
