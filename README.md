# Lauki Phones Voice Agent 🎙️📱

## Voice Agent

A real-time voice-based customer support agent for **Lauki Phones** — a fictional Indian telecom company. Customers can speak to an AI assistant over a live audio stream to check account balances, get information about plans and pricing, check network coverage, receive plan recommendations, and escalate issues to human support.

The agent uses a separate telecom knowledge file for static information and tools for dynamic customer-related queries.

**Built with:** LiveKit Agents, Python, LangChain, OpenRouter, and OpenAI-compatible LLM APIs.

---

## Workflow

From the moment the user speaks until the agent plays back its voice response:

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Inter, Arial','fontSize':'14px','primaryColor':'#ffffff','primaryBorderColor':'#cbd5e1','primaryTextColor':'#1e293b','lineColor':'#94a3b8'}}}%%
flowchart TD
    A([🎤 User speaks]):::io
    B[Audio Capture<br/><small>LiveKit</small>]
    C[Speech-to-Text<br/><small>Deepgram Nova-3</small>]
    D[Turn Detection<br/><small>LiveKit Inbuilt</small>]
    E[LLM Processing<br/><small>DeepSeek Chat via OpenRouter</small>]
    F{Tool needed?}:::decision
    G[LangChain Tools<br/><small>Plan search · Balance · Network · Escalation</small>]
    H[Direct Response]
    I[Response Generation<br/><small>LLM · streamed</small>]
    J[Text-to-Speech<br/><small>Inworld TTS-2 · Ashley</small>]
    K([🔊 Voice response played]):::io

    A --> B --> C --> D --> E --> F
    F -- Yes --> G
    F -- No --> H
    G -. result .-> E
    G --> I
    H --> I
    I --> J --> K

    classDef io fill:#f1f5f9,stroke:#64748b,stroke-width:1.5px,color:#0f172a
    classDef decision fill:#fff7ed,stroke:#fb923c,stroke-width:1.5px,color:#7c2d12
    style B stroke:#cbd5e1
    style C stroke:#cbd5e1
    style D stroke:#cbd5e1
    style E stroke:#cbd5e1
    style G stroke:#cbd5e1
    style H stroke:#cbd5e1
    style I stroke:#cbd5e1
    style J stroke:#cbd5e1
```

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