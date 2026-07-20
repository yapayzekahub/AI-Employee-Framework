# AI Employee OS

Build secure, observable, and provider-independent AI employees.

AI Employee OS is an open-source developer framework for creating production-ready AI employees with short-term/long-term memory, plugin tools, workflow orchestration, Model Context Protocol (MCP) integrations, human-in-the-loop approvals, and multi-provider LLM support.

## Getting Started

### Installation

```bash
pip install -e .
```

### Create an Agent

To create a new customer support agent:

```bash
ai-employee create customer-support
```

### Start Local Services

To spin up the PostgreSQL, Redis, REST API, and Dashboard container environment:

```bash
docker compose up --build
```

### CLI Operations

```bash
# Run doctor check
ai-employee doctor

# Chat with the agent via terminal
ai-employee chat customer-support
```

## Features

* **Multi-provider LLM Gateway**: Seamlessly connect OpenAI, Anthropic, Gemini, or local Ollama instances.
* **Dual-layer Memory**: Short-term sliding session memory and long-term semantically-searchable PostgreSQL vector memory.
* **Plugin-based Tool Registry**: Define Pydantic-validated tools with custom permission layers.
* **Human Approval Workflows**: Block high-risk tool runs (e.g. refunds, database deletes) until a human admin approves via the Web Dashboard.
* **REST API & Dashboard**: Modern administration interface for telemetry tracking, message streaming, and agent management.
