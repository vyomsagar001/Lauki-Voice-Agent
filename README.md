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

## Data Architecture

**LiveKit ▪ Deepgram ▪ LangChain ▪ DeepSeek ▪ Inworld TTS**

```mermaid
%%{init: {'theme':'base','themeVariables':{'fontFamily':'Inter, Arial, sans-serif','fontSize':'16px','lineColor':'#64748b'},'flowchart':{'curve':'basis','nodeSpacing':45,'rankSpacing':55,'padding':20}}}%%
flowchart TD

    %% ───────── INGESTION & SPEECH PROCESSING ─────────
    subgraph S1["🔵  INGESTION & SPEECH PROCESSING"]
        direction TB
        A["📞 <b>Caller Speaks</b><br/>Audio Input into LiveKit Session"]
        B["🎙️ <b>Speech to Text (STT)</b><br/>Deepgram Nova-3 · Multilingual Transcription"]
        C["⏱️ <b>Turn Detection</b><br/>Caller Finished Detection · Endpointing"]
        A --> B --> C
    end

    %% ───────── LLM ORCHESTRATION & REASONING ─────────
    subgraph S2["🟣  LLM ORCHESTRATION & REASONING"]
        direction TB
        D["🧠 <b>LLM Agent (Orchestrator)</b><br/>LangChain Graph · DeepSeek LLM"]

        subgraph S3["🟢  TOOL LOOP (LangGraph)"]
            direction LR
            E{"<b>Tool needed?</b><br/>LLM Decides"}
            F["<b>Tool Call</b><br/>name + args"]
            G["<b>Execution</b><br/>Python lookup"]
            H["<b>Result to LLM</b><br/>ToolMessage"]
            T["<b>Available Tools</b><br/><br/>• Search Plans (search_plans) — Plans & billing<br/>• Check Account Balance (check_account_balance) — Phone account lookup<br/>• Check Network Status (check_network_status) — City coverage<br/>• Get Plan Recommendation (get_plan_recommendation) — Usage pattern matching<br/>• Get Plan Details (get_plan_details) — Specific plan data<br/>• Escalate to Support (escalate_to_support) — Live agent transfer"]

            E -- Yes --> F --> G --> H
            H -. loop back .-> E
            G --> T
        end

        D --> E
    end

    %% ───────── RESPONSE & SPEECH OUTPUT ─────────
    I["💬 <b>Final Reply</b><br/>Speech-Filtered Text Stream"]
    J["🔤 <b>Text to Speech (TTS)</b><br/>Inworld TTS · Voice Synthesis"]
    K["🎧 <b>Caller Hears Reply</b><br/>Audio Streamed to LiveKit Room"]

    C --> D
    E -- No --> I
    I --> J --> K
    K -. Next Turn Cycle .-> A

    %% ───────── LEGEND ─────────
    subgraph LG["Legend"]
        direction LR
        L1["🟦 Voice Pipeline"]
        L2["🟪 LLM & Logic"]
        L3["🟩 Tools & Execution"]
        L1 ~~~ L2 ~~~ L3
    end
    K ~~~ LG

    %% ───────── STYLES ─────────
    classDef voice fill:#eff6ff,stroke:#3b82f6,stroke-width:2px,color:#1e3a8a,rx:12,ry:12
    classDef llm fill:#f5f3ff,stroke:#8b5cf6,stroke-width:2px,color:#4c1d95,rx:12,ry:12
    classDef tool fill:#ecfdf5,stroke:#10b981,stroke-width:2px,color:#064e3b,rx:12,ry:12
    classDef decision fill:#ffffff,stroke:#8b5cf6,stroke-width:2.5px,color:#4c1d95
    classDef legendV fill:#eff6ff,stroke:#3b82f6,color:#1e3a8a
    classDef legendL fill:#f5f3ff,stroke:#8b5cf6,color:#4c1d95
    classDef legendT fill:#ecfdf5,stroke:#10b981,color:#064e3b

    class A,B,C,J,K voice
    class D,H,I llm
    class F,G,T tool
    class E decision
    class L1 legendV
    class L2 legendL
    class L3 legendT

    style S1 fill:#f8fbff,stroke:#bfdbfe,stroke-width:2px,color:#1d4ed8
    style S2 fill:#fbfaff,stroke:#ddd6fe,stroke-width:2px,color:#6d28d9
    style S3 fill:#f0fdf4,stroke:#10b981,stroke-width:2.5px,color:#047857
    style LG fill:#ffffff,stroke:#e2e8f0,stroke-width:1px,color:#475569
```

---

Copyright © Codebasics Inc. All rights reserved.