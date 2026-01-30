from deployment_agent.models.deployment_spec import DeploymentSpec
from deployment_agent.models.analysis import AnalysisResult
from deployment_agent.models.advice import LLMAdvice


class TestDeploymentSpec:
    def test_from_analysis_and_advice(self, sample_analysis: AnalysisResult, sample_advice: LLMAdvice) -> None:
        spec = DeploymentSpec.from_analysis_and_advice(sample_analysis, sample_advice)

        assert spec.name == "test-app"
        assert spec.namespace == "test-app"
        assert spec.image == "test-app:latest"
        assert spec.replicas == 2
        assert spec.ports == [8000]
        assert spec.labels["app"] == "test-app"

    def test_overrides(self, sample_analysis: AnalysisResult, sample_advice: LLMAdvice) -> None:
        spec = DeploymentSpec.from_analysis_and_advice(
            sample_analysis, sample_advice,
            namespace="production",
            image="registry.io/test-app:v1.0",
            replicas=5,
        )

        assert spec.namespace == "production"
        assert spec.image == "registry.io/test-app:v1.0"
        assert spec.replicas == 5

    def test_health_check_port_alignment(self, sample_analysis: AnalysisResult, sample_advice: LLMAdvice) -> None:
        sample_advice.health_check.port = 9999  # mismatched port
        spec = DeploymentSpec.from_analysis_and_advice(sample_analysis, sample_advice)

        assert spec.health_check.port == 8000  # should align to detected port
