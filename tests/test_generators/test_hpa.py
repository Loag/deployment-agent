from deployment_agent.generators.hpa import HPAGenerator
from deployment_agent.models.deployment_spec import DeploymentSpec


class TestHPAGenerator:
    def setup_method(self) -> None:
        self.generator = HPAGenerator()

    def test_generate(self) -> None:
        spec = DeploymentSpec(
            name="test-app",
            namespace="test-ns",
            image="test-app:latest",
            replicas=2,
            ports=[8000],
            labels={"app": "test-app"},
        )

        manifest = self.generator.generate(spec)

        assert manifest is not None
        assert manifest["kind"] == "HorizontalPodAutoscaler"
        assert manifest["spec"]["minReplicas"] == 2
        assert manifest["spec"]["maxReplicas"] == 6

    def test_skip_single_replica(self) -> None:
        spec = DeploymentSpec(
            name="test-app",
            namespace="default",
            image="test-app:latest",
            replicas=1,
            ports=[8000],
            labels={"app": "test-app"},
        )

        manifest = self.generator.generate(spec)
        assert manifest is None
