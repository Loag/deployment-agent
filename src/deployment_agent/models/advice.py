from pydantic import BaseModel, Field


class ResourceSpec(BaseModel):
    cpu_request: str = "100m"
    cpu_limit: str = "500m"
    memory_request: str = "128Mi"
    memory_limit: str = "256Mi"


class HealthCheckSpec(BaseModel):
    path: str = "/health"
    port: int = 8080
    initial_delay_seconds: int = 10
    period_seconds: int = 15


class IngressSpec(BaseModel):
    enabled: bool = False
    host: str = ""
    tls: bool = False


class LLMAdvice(BaseModel):
    resources: ResourceSpec = Field(default_factory=ResourceSpec)
    health_check: HealthCheckSpec = Field(default_factory=HealthCheckSpec)
    env_vars: dict[str, str] = Field(default_factory=dict)
    replicas: int = 2
    ingress: IngressSpec = Field(default_factory=IngressSpec)
    considerations: list[str] = Field(default_factory=list)
