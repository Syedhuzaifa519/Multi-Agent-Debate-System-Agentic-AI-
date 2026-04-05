import asyncio
import json
from rich.console import Console
from llm.config import OrchestratorConfig
from orchestration.orchestrator import DebateOrchestrator
from dotenv import load_dotenv

load_dotenv()
console = Console()

async def interactive_cli():
    console.print("[bold blue]Multi-Agent Debate System Initialization[/bold blue]")
    config = OrchestratorConfig()
    orchestrator = DebateOrchestrator(config)
    
    while True:
        task = console.input("\n[bold yellow]Enter task (or 'exit' to stop):[/bold yellow] ")
        if task.lower() in ['exit', 'quit']:
            break
            
        pattern = console.input("[bold green]Enter pattern (linear/debate/blackboard/hierarchical/auto) [auto]:[/bold green] ")
        if not pattern:
            pattern = "auto"
            
        with console.status(f"[bold cyan]Running {pattern} debate pipeline...[/bold cyan]") as status:
            result = await orchestrator.run(task, pattern=pattern)
            
        console.print(f"\n[bold magenta]Final Output ({result.pattern} pattern, {result.rounds} rounds):[/bold magenta]")
        console.print(result.final_output)
        
        console.print("\n[bold cyan]Judging Verdict:[/bold cyan]")
        console.print(f"Average Score: {result.judgment.average_score}/10.0")
        console.print(f"Verdict: {result.judgment.verdict}")
        console.print(f"Reasoning: {result.judgment.reasoning}")
        
        console.print(f"\n[green]Total Cost: ${result.total_cost:.4f}[/green]")
        console.print(f"[green]Total Tokens: {result.total_tokens}[/green]")

if __name__ == "__main__":
    asyncio.run(interactive_cli())
