from deployment_agent.advisors.base import BaseAdvisor
from deployment_agent.models.analysis import AnalysisResult
from deployment_agent.models.advice import (
    LLMAdvice,
    ResourceSpec,
    HealthCheckSpec,
    IngressSpec,
)

FRAMEWORK_RESOURCES: dict[str, ResourceSpec] = {
    "spring-boot": ResourceSpec(
        cpu_request="250m", cpu_limit="1000m",
        memory_request="512Mi", memory_limit="1Gi",
    ),
    "django": ResourceSpec(
        cpu_request="100m", cpu_limit="500m",
        memory_request="256Mi", memory_limit="512Mi",
    ),
    "nextjs": ResourceSpec(
        cpu_request="200m", cpu_limit="500m",
        memory_request="256Mi", memory_limit="512Mi",
    ),
}

FRAMEWORK_HEALTH_PATHS: dict[str, str] = {
    "django": "/health/",
    "flask": "/health",
    "fastapi": "/health",
    "express": "/health",
    "nextjs": "/api/health",
    "spring-boot": "/actuator/health",
    "gin": "/health",
    "actix": "/health",
    "axum": "/health",
}


class DefaultAdvisor(BaseAdvisor):
    def advise(self, analysis: AnalysisResult) -> LLMAdvice:
        resources = FRAMEWORK_RESOURCES.get(analysis.framework, ResourceSpec())

        port = analysis.detected_ports[0] if analysis.detected_ports else 8080
        health_path = FRAMEWORK_HEALTH_PATHS.get(analysis.framework, "/health")

        health_check = HealthCheckSpec(
            path=health_path,
            port=port,
            initial_delay_seconds=10,
            period_seconds=15,
        )

        return LLMAdvice(
            resources=resources,
            health_check=health_check,
            env_vars={},
            replicas=2,
            ingress=IngressSpec(enabled=False),
            considerations=[],
        )
