from pathlib import Path
from typing import Annotated, Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from deployment_agent.container import Container
from deployment_agent.models.analysis import AnalysisResult
from deployment_agent.models.deployment_spec import DeploymentSpec

app = typer.Typer(
    name="deploy-agent",
    help="Analyze a git repo and generate production-ready Kubernetes manifests.",
    no_args_is_help=True,
)

console = Console()

MANIFEST_NAMES = ["namespace", "deployment", "service", "ingress", "configmap", "hpa"]


@app.command()
def analyze(
    repo_path: Annotated[Path, typer.Argument(help="Path to the git repository to analyze")],
    output_dir: Annotated[Path, typer.Option("--output-dir", "-o", help="Directory for manifest output")] = Path("./k8s"),
    stdout: Annotated[bool, typer.Option("--stdout", help="Print manifests to stdout instead of files")] = False,
    namespace: Annotated[Optional[str], typer.Option("--namespace", "-n", help="Kubernetes namespace")] = None,
    skip_llm: Annotated[bool, typer.Option("--skip-llm", help="Skip LLM advisor, use defaults")] = False,
    image: Annotated[Optional[str], typer.Option("--image", help="Override container image name")] = None,
    replicas: Annotated[Optional[int], typer.Option("--replicas", help="Override replica count")] = None,
) -> None:
    """Analyze a repository and generate Kubernetes manifests."""
    repo_path = repo_path.resolve()

    if not repo_path.is_dir():
        console.print(f"[red]Error:[/red] {repo_path} is not a directory")
        raise typer.Exit(code=1)

    container = Container(
        skip_llm=skip_llm,
        stdout=stdout,
        output_dir=output_dir,
    )

    # Stage 1: Analyze
    console.print("[bold]Stage 1:[/bold] Analyzing repository...")
    initial = AnalysisResult(
        repo_path=repo_path,
        repo_name=repo_path.name,
    )
    pipeline = container.analyzer_pipeline()
    analysis = pipeline.run(initial)

    _print_analysis(analysis)

    # Stage 2: Advise
    if skip_llm:
        console.print("\n[bold]Stage 2:[/bold] Using default advisor (--skip-llm)")
    else:
        console.print("\n[bold]Stage 2:[/bold] Getting LLM advice...")
    advisor = container.advisor()
    advice = advisor.advise(analysis)

    # Stage 3: Generate
    console.print("\n[bold]Stage 3:[/bold] Generating Kubernetes manifests...")
    spec = DeploymentSpec.from_analysis_and_advice(
        analysis, advice,
        namespace=namespace,
        image=image,
        replicas=replicas,
    )

    gen_pipeline = container.generator_pipeline()
    manifests = gen_pipeline.run(spec)

    # Derive names for each manifest
    names = [m["kind"].lower() for m in manifests]

    # Output
    handler = container.output_handler()
    handler.write(manifests, names)

    if not stdout:
        console.print(f"\n[green]Wrote {len(manifests)} manifests to {output_dir}/[/green]")
        for name in names:
            console.print(f"  - {name}.yaml")

    if advice.considerations:
        console.print("\n[bold yellow]Considerations:[/bold yellow]")
        for note in advice.considerations:
            console.print(f"  - {note}")


def _print_analysis(analysis: AnalysisResult) -> None:
    table = Table(title="Repository Analysis", show_header=False, border_style="blue")
    table.add_column("Property", style="bold")
    table.add_column("Value")

    table.add_row("Repository", analysis.repo_name)
    table.add_row("Language", analysis.language or "unknown")
    table.add_row("Framework", analysis.framework or "none detected")
    table.add_row("Ports", ", ".join(str(p) for p in analysis.detected_ports) or "none")
    table.add_row("Dockerfile", "yes" if analysis.dockerfile.exists else "no")
    table.add_row("Dependencies", str(len(analysis.dependencies)))
    table.add_row("Has Tests", "yes" if analysis.has_tests else "no")

    console.print(table)
