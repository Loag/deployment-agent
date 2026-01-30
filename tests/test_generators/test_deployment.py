from deployment_agent.generators.deployment import DeploymentGenerator
from deployment_agent.models.deployment_spec import DeploymentSpec
from deployment_agent.models.advice import ResourceSpec, HealthCheckSpec


class TestDeploymentGenerator:
    def setup_method(self) -> None:
        self.generator = DeploymentGenerator()

    def test_generate(self) -> None:
        spec = DeploymentSpec(
            name="test-app",
            namespace="test-ns",
            image="test-app:v1",
            replicas=3,
            ports=[8000],
            resources=ResourceSpec(),
            health_check=HealthCheckSpec(path="/health", port=8000),
            labels={"app": "test-app", "managed-by": "deployment-agent"},
        )

        manifest = self.generator.generate(spec)

        assert manifest is not None
        assert manifest["kind"] == "Deployment"
        assert manifest["metadata"]["name"] == "test-app"
        assert manifest["metadata"]["namespace"] == "test-ns"
        assert manifest["spec"]["replicas"] == 3

        container = manifest["spec"]["template"]["spec"]["containers"][0]
        assert container["image"] == "test-app:v1"
        assert container["ports"] == [{"containerPort": 8000}]
        assert "livenessProbe" in container
        assert "readinessProbe" in container

    def test_env_vars(self) -> None:
        spec = DeploymentSpec(
            name="test-app",
            namespace="default",
            image="test-app:latest",
            ports=[8000],
            env_vars={"NODE_ENV": "production", "PORT": "8000"},
            labels={"app": "test-app"},
        )

        manifest = self.generator.generate(spec)
        container = manifest["spec"]["template"]["spec"]["containers"][0]

        assert len(container["env"]) == 2
        env_names = {e["name"] for e in container["env"]}
        assert "NODE_ENV" in env_names
        assert "PORT" in env_names
