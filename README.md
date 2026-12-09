# Lauki Phones Voice Agent 🎙️📱

## Voice Agent

A real-time voice-based customer support agent for **Lauki Phones** — a fictional Indian telecom company. Customers can speak to an AI assistant over a live audio stream to check account balances, get information about plans and pricing, check network coverage, receive plan recommendations, and escalate issues to human support.

The agent uses a separate telecom knowledge file for static information and tools for dynamic customer-related queries.

**Built with:** LiveKit Agents, Python, LangChain, OpenRouter, and OpenAI-compatible LLM APIs.

---

## Getting Started

### Prerequisites

- Python `>= 3.12`
- [LiveKit Cloud](https://livekit.io/) credentials (URL, API Key, API Secret)
- [OpenRouter](https://openrouter.ai/) API Key

### Installation

```bash
# Install dependencies
uv sync  # or: pip install -e .

# Configure environment
cp .env.example .env
# Add your LiveKit and OpenRouter credentials to .env

# Activate virtual environment
source .venv/bin/activate

# Start the voice agent
python -m voice_agent.main console
```

---

## Knowledge Base

Static telecom information is maintained in:

```text
knowledge/telecom_knowledge.md
```

It contains information about:

- Plans and pricing
- Billing and payments
- Network coverage and 5G
- Customer-support guidelines

The agent loads this file directly instead of using a vector database or PDF-based RAG pipeline.

---

## Example Prompts

| Try saying… | What happens |
|---|---|
| *"What plans do you offer?"* | Provides plan information from the knowledge base |
| *"What's the 5G coverage in Bangalore?"* | Checks network status by region |
| *"What is my account balance?"* | Looks up the customer's account balance |
| *"Which plan would you recommend?"* | Recommends a suitable plan |
| *"I want to speak to a human"* | Creates a support ticket and escalates |

---

Copyright © Codebasics Inc. All rights reserved.