import os
import sys
import yaml
import click
import shutil
import asyncio
from rich.console import Console
from rich.table import Table

console = Console()

@click.group()
def app():
    """AI Employee OS CLI - Build, run, and manage AI Employees."""
    pass

@app.command()
@click.argument("name")
@click.option("--blank", is_flag=True, help="Create an empty skeleton agent configuration.")
def create(name: str, blank: bool):
    """Scaffold a new agent project and directories."""
    project_dir = os.path.join(os.getcwd(), name)
    if os.path.exists(project_dir):
        console.print(f"[bold red]Error:[/bold red] Directory '{name}' already exists.")
        sys.exit(1)

    console.print(f"Scaffolding AI Employee project in [bold green]{project_dir}[/bold green]...")
    
    # Create directories
    os.makedirs(os.path.join(project_dir, "prompts"), exist_ok=True)
    os.makedirs(os.path.join(project_dir, "tools"), exist_ok=True)
    os.makedirs(os.path.join(project_dir, "workflows"), exist_ok=True)
    os.makedirs(os.path.join(project_dir, "knowledge"), exist_ok=True)
    os.makedirs(os.path.join(project_dir, "tests"), exist_ok=True)

    # Scaffolding content based on type
    if blank:
        agent_config = {
            "agent": {
                "id": name,
                "name": name.capitalize(),
                "version": "0.1.0",
                "description": "Custom blank agent",
                "language": "en"
            },
            "provider": {
                "name": "openai",
                "model": "gpt-4o",
                "temperature": 0.5,
                "max_tokens": 1000
            },
            "memory": {
                "short_term": {"enabled": True, "max_messages": 10},
                "long_term": {"enabled": False, "provider": "sqlite", "retrieval_limit": 3}
            },
            "tools": [],
            "approval": {"required_for": []},
            "guardrails": {
                "pii_protection": True,
                "prompt_injection_detection": True,
                "output_validation": True
            }
        }
        instructions = "You are a custom blank agent."
    else:
        # Default is Customer Support
        agent_config = {
            "agent": {
                "id": "customer-support",
                "name": "Pelin",
                "version": "0.1.0",
                "description": "Customer support and product assistant",
                "language": "tr"
            },
            "provider": {
                "name": "openai",
                "model": "gpt-4o",
                "temperature": 0.3,
                "max_tokens": 2000
            },
            "memory": {
                "short_term": {"enabled": True, "max_messages": 20},
                "long_term": {"enabled": True, "provider": "sqlite", "retrieval_limit": 5}
            },
            "tools": ["product_search", "customer_lookup", "create_order"],
            "approval": {
                "required_for": ["create_order"]
            },
            "guardrails": {
                "pii_protection": True,
                "prompt_injection_detection": True,
                "output_validation": True
            }
        }
        instructions = (
            "Müşterilere yardım etmeye istekli ve nazik bir destek temsilcisisiniz.\n"
            "Müşteriler sipariş veya ürün sorduğunda araçları kullanın.\n"
            "Önemli: Sipariş oluşturmadan (create_order) önce müşteriye bunun bir insan onayı gerektireceğini belirtin."
        )

    # Write config
    with open(os.path.join(project_dir, "agent.yaml"), "w", encoding="utf-8") as f:
        yaml.safe_dump(agent_config, f, sort_keys=False)

    # Write prompts
    with open(os.path.join(project_dir, "prompts", "instructions.txt"), "w", encoding="utf-8") as f:
        f.write(instructions)

    # Write docker compose example
    docker_compose = {
        "version": "3.8",
        "services": {
            "agent": {
                "image": "python:3.12-slim",
                "volumes": [".:/workspace"],
                "working_dir": "/workspace",
                "command": "pip install ai-employee-os && ai-employee chat customer-support"
            }
        }
    }
    with open(os.path.join(project_dir, "docker-compose.yml"), "w", encoding="utf-8") as f:
        yaml.safe_dump(docker_compose, f, sort_keys=False)

    # Write env template
    with open(os.path.join(project_dir, ".env.example"), "w", encoding="utf-8") as f:
        f.write("OPENAI_API_KEY=your_key_here\nANTHROPIC_API_KEY=your_key_here\n")

    # Write README
    with open(os.path.join(project_dir, "README.md"), "w", encoding="utf-8") as f:
        f.write(f"# {name.capitalize()} Agent\n\nGenerated with AI Employee OS.\n\nRun:\n```bash\ncd {name}\nai-employee chat .\n```\n")

    console.print(f"[bold green]✓[/bold green] Scaffolding completed for '{name}'.")

@app.command()
def doctor():
    """Verify local system status, environment variables, and databases."""
    console.print("[bold]AI Employee OS Doctor[/bold]\n")
    
    # 1. Python version
    python_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    console.print(f"[green]✓[/green] Python version ({python_ver})")

    # 2. Check Docker
    docker_check = shutil.which("docker")
    if docker_check:
        console.print("[green]✓[/green] Docker installed")
    else:
        console.print("[yellow]✗[/yellow] Docker not found")

    # 3. DB Check
    db_url = os.getenv("DATABASE_URL", "sqlite:///aiemployee.db")
    if "sqlite" in db_url:
        console.print(f"[green]✓[/green] SQLite database config ({db_url})")
    else:
        # Check pg connection
        try:
            import psycopg2
            conn = psycopg2.connect(db_url, connect_timeout=3)
            conn.close()
            console.print("[green]✓[/green] PostgreSQL database connection")
        except Exception as e:
            console.print(f"[red]✗[/red] PostgreSQL connection failed: {e}")

    # 4. Redis Check
    redis_url = os.getenv("REDIS_URL")
    if redis_url:
        try:
            import redis
            r = redis.from_url(redis_url, socket_timeout=2)
            r.ping()
            console.log("[green]✓[/green] Redis server connection")
        except Exception as e:
            console.print(f"[red]✗[/red] Redis connection failed: {e}")
    else:
        console.print("[yellow]✗[/yellow] Redis config URL missing (optional in dev)")

    # 5. LLM Credentials
    openai_key = os.getenv("OPENAI_API_KEY")
    anthropic_key = os.getenv("ANTHROPIC_API_KEY")
    
    if openai_key:
        console.print("[green]✓[/green] OpenAI API key configured")
    else:
        console.print("[yellow]✗[/yellow] OpenAI API key missing")

    if anthropic_key:
        console.print("[green]✓[/green] Anthropic API key configured")
    else:
        console.print("[yellow]✗[/yellow] Anthropic API key missing")

    console.print("\n[bold green]Doctor report compiled successfully.[/bold green]")

@app.command()
@click.argument("config_path", default=".")
@click.option("--conversation-id", default=None, help="Explicit conversation UUID.")
@click.option("--user-id", default="default-user", help="User identity.")
def chat(config_path: str, conversation_id: str, user_id: str):
    """Start an interactive chat session with an agent in the terminal."""
    # Resolve paths
    if config_path == ".":
        config_path = os.getcwd()
    
    yaml_path = config_path if config_path.endswith(".yaml") else os.path.join(config_path, "agent.yaml")
    instructions_path = os.path.join(os.path.dirname(yaml_path), "prompts", "instructions.txt")

    if not os.path.exists(yaml_path):
        console.print(f"[bold red]Error:[/bold red] agent.yaml not found at {yaml_path}")
        sys.exit(1)

    # Load configuration
    try:
        from agent_core import AgentConfig, AgentRunner
        from llm_providers import get_provider
        from memory import engine, Base, SessionLocal, MemoryService
        from approvals import ApprovalManager

        # Ensure database tables exist
        Base.metadata.create_all(bind=engine)
        db = SessionLocal()

        config = AgentConfig.load_from_yaml(yaml_path)
        instructions = ""
        if os.path.exists(instructions_path):
            with open(instructions_path, "r", encoding="utf-8") as f:
                instructions = f.read()

        # Wire dependencies
        provider = get_provider(config.provider.name, model=config.provider.model)
        mem_service = MemoryService(db)
        approval_mgr = ApprovalManager(mem_service)

        runner = AgentRunner(
            config=config,
            provider=provider,
            memory_service=mem_service,
            approval_manager=approval_mgr,
            instructions=instructions
        )

        # Create or resolve conversation
        if not conversation_id:
            conv = mem_service.create_conversation(agent_id=config.agent.id, user_id=user_id, channel="cli")
            conversation_id = conv.id
        else:
            conv = mem_service.get_conversation(conversation_id)
            if not conv:
                conv = mem_service.create_conversation(agent_id=config.agent.id, user_id=user_id, channel="cli")
                conversation_id = conv.id

        console.print(f"\n[bold green]Chat session started with {config.agent.name}.[/bold green]")
        console.print(f"Conversation ID: [yellow]{conversation_id}[/yellow]")
        console.print("Type 'exit' or 'quit' to end the chat.\n")

        # Chat loop
        async def run_loop():
            while True:
                user_input = click.prompt("You")
                if user_input.strip().lower() in ("exit", "quit"):
                    break
                
                try:
                    with console.status(f"[bold blue]{config.agent.name} thinking...[/bold blue]"):
                        res = await runner.run(conversation_id, user_input)
                    
                    console.print(f"[bold purple]{config.agent.name}[/bold purple]: {res['content']}")
                    if res.get("status") == "pending_approval":
                        console.print(f"[bold yellow]↪ Pending Action ID: {res['approval_id']} (requires dashboard approval)[/bold yellow]")
                except Exception as e:
                    console.print(f"[bold red]Error in Agent Runner:[/bold red] {e}")

        asyncio.run(run_loop())

    except Exception as e:
        console.print(f"[bold red]Crash:[/bold red] Failed to initialize runner: {e}")
        sys.exit(1)

@app.command()
@click.option("--port", default=8000, help="REST API port.")
def dev(port: int):
    """Start local API web development server."""
    import uvicorn
    console.print(f"Launching FastAPI Server on port {port}...")
    uvicorn.run("api.main:app", host="0.0.0.0", port=port, reload=True)

if __name__ == "__main__":
    app()
