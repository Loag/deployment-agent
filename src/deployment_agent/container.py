from pathlib import Path

import anthropic

from deployment_agent.analyzers.base import BaseAnalyzer
from deployment_agent.analyzers.language import LanguageAnalyzer
from deployment_agent.analyzers.framework import FrameworkAnalyzer
from deployment_agent.analyzers.port import PortAnalyzer
from deployment_agent.analyzers.docker_file import DockerfileAnalyzer
from deployment_agent.analyzers.dependency import DependencyAnalyzer
from deployment_agent.analyzers.pipeline import AnalyzerPipeline
from deployment_agent.advisors.base import BaseAdvisor
from deployment_agent.advisors.default_advisor import DefaultAdvisor
from deployment_agent.advisors.llm_advisor import LLMAdvisor
from deployment_agent.generators.base import BaseGenerator
from deployment_agent.generators.namespace import NamespaceGenerator
from deployment_agent.generators.deployment import DeploymentGenerator
from deployment_agent.generators.service import ServiceGenerator
from deployment_agent.generators.ingress import IngressGenerator
from deployment_agent.generators.configmap import ConfigMapGenerator
from deployment_agent.generators.hpa import HPAGenerator
from deployment_agent.generators.pipeline import GeneratorPipeline
from deployment_agent.output.base import BaseOutputHandler
from deployment_agent.output.file_writer import FileWriter
from deployment_agent.output.stdout_writer import StdoutWriter


class Container:
    def __init__(
        self,
        skip_llm: bool = False,
        stdout: bool = False,
        output_dir: Path = Path("./k8s"),
    ) -> None:
        self._skip_llm = skip_llm
        self._stdout = stdout
        self._output_dir = output_dir

    def analyzer_pipeline(self) -> AnalyzerPipeline:
        analyzers: list[BaseAnalyzer] = [
            LanguageAnalyzer(),
            FrameworkAnalyzer(),
            PortAnalyzer(),
            DockerfileAnalyzer(),
            DependencyAnalyzer(),
        ]
        return AnalyzerPipeline(analyzers)

    def advisor(self) -> BaseAdvisor:
        if self._skip_llm:
            return DefaultAdvisor()

        try:
            client = anthropic.Anthropic()
            return LLMAdvisor(client=client)
        except Exception:
            return DefaultAdvisor()

    def generator_pipeline(self) -> GeneratorPipeline:
        generators: list[BaseGenerator] = [
            NamespaceGenerator(),
            DeploymentGenerator(),
            ServiceGenerator(),
            IngressGenerator(),
            ConfigMapGenerator(),
            HPAGenerator(),
        ]
        return GeneratorPipeline(generators)

    def output_handler(self) -> BaseOutputHandler:
        if self._stdout:
            return StdoutWriter()
        return FileWriter(self._output_dir)
