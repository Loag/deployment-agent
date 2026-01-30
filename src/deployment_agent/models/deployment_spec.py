from pydantic import BaseModel, Field

from deployment_agent.models.analysis import AnalysisResult
from deployment_agent.models.advice import LLMAdvice, ResourceSpec, HealthCheckSpec, IngressSpec


class DeploymentSpec(BaseModel):
    name: str
    namespace: str
    image: str
    replicas: int = 2
    ports: list[int] = Field(default_factory=list)
    resources: ResourceSpec = Field(default_factory=ResourceSpec)
    health_check: HealthCheckSpec = Field(default_factory=HealthCheckSpec)
    env_vars: dict[str, str] = Field(default_factory=dict)
    ingress: IngressSpec = Field(default_factory=IngressSpec)
    labels: dict[str, str] = Field(default_factory=dict)

    @classmethod
    def from_analysis_and_advice(
        cls,
        analysis: AnalysisResult,
        advice: LLMAdvice,
        namespace: str | None = None,
        image: str | None = None,
        replicas: int | None = None,
    ) -> "DeploymentSpec":
        name = analysis.repo_name
        resolved_namespace = namespace or name
        resolved_image = image or f"{name}:latest"
        resolved_replicas = replicas or advice.replicas

        ports = analysis.detected_ports or [advice.health_check.port]

        labels = {
            "app": name,
            "managed-by": "deployment-agent",
        }

        health_check = advice.health_check
        if ports and health_check.port not in ports:
            health_check = health_check.model_copy(update={"port": ports[0]})

        return cls(
            name=name,
            namespace=resolved_namespace,
            image=resolved_image,
            replicas=resolved_replicas,
            ports=ports,
            resources=advice.resources,
            health_check=health_check,
            env_vars=advice.env_vars,
            ingress=advice.ingress,
            labels=labels,
        )
