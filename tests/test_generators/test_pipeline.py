from deployment_agent.generators.pipeline import GeneratorPipeline
from deployment_agent.generators.namespace import NamespaceGenerator
from deployment_agent.generators.deployment import DeploymentGenerator
from deployment_agent.generators.service import ServiceGenerator
from deployment_agent.generators.ingress import IngressGenerator
from deployment_agent.generators.configmap import ConfigMapGenerator
from deployment_agent.generators.hpa import HPAGenerator
from deployment_agent.models.deployment_spec import DeploymentSpec
from deployment_agent.models.advice import IngressSpec


class TestGeneratorPipeline:
    def test_full_pipeline(self) -> None:
        pipeline = GeneratorPipeline([
            NamespaceGenerator(),
            DeploymentGenerator(),
            ServiceGenerator(),
            IngressGenerator(),
            ConfigMapGenerator(),
            HPAGenerator(),
        ])

        spec = DeploymentSpec(
            name="test-app",
            namespace="test-ns",
            image="test-app:v1",
            replicas=2,
            ports=[8000],
            labels={"app": "test-app", "managed-by": "deployment-agent"},
        )

        manifests = pipeline.run(spec)
        kinds = [m["kind"] for m in manifests]

        assert "Namespace" in kinds
        assert "Deployment" in kinds
        assert "Service" in kinds
        assert "HorizontalPodAutoscaler" in kinds
        # No ingress (disabled) and no configmap (no env vars)
        assert "Ingress" not in kinds
        assert "ConfigMap" not in kinds

    def test_pipeline_with_ingress(self) -> None:
        pipeline = GeneratorPipeline([
            IngressGenerator(),
        ])

        spec = DeploymentSpec(
            name="test-app",
            namespace="test-ns",
            image="test-app:v1",
            ports=[8000],
            ingress=IngressSpec(enabled=True, host="test.example.com", tls=True),
            labels={"app": "test-app"},
        )

        manifests = pipeline.run(spec)
        assert len(manifests) == 1
        assert manifests[0]["kind"] == "Ingress"
        assert manifests[0]["spec"]["tls"][0]["hosts"] == ["test.example.com"]
