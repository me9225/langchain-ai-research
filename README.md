# ⛓️‍💥 NotebookLM Mini - LangChain Agent

## 📌 Project Overview

NotebookLM Mini is a LangChain-based AI Agent designed to collect information from the web on a topic chosen by the user.

The project is a simplified implementation inspired by Google's NotebookLM and focuses only on the information-gathering stage:

1. The user provides a research topic.
2. The Agent performs autonomous web searches using Tavily.
3. Relevant sources are collected.
4. The user reviews and approves the sources through a Human-In-The-Loop workflow.
5. The Agent stores the execution state using a Checkpointer.
6. A preliminary summary is generated based on the approved sources.

---

## 🎯 Learning Objectives

This project demonstrates several core AI Engineering concepts:

* Building AI Agents with LangChain
* Integrating external search tools (Tavily)
* Using Tools within an Agent workflow
* Managing memory with a Checkpointer
* Implementing Human-In-The-Loop (HITL)
* Creating a simple user interface

---

## 🛠️ Technology Stack

* Python 3.11+
* LangChain
* Tavily Search API
* Streamlit or Gradio
* LangGraph Checkpointer
* OpenAI API

---

## 📂 Project Structure

```
langchain-ai-research/
├── src/
│   ├── agent.py                 # Stage A: Basic research agent with Tavily
│   ├── agent_with_hitl.py       # Stage B: Agent with Human-in-the-Loop
│   ├── checkpointer.py          # Stage B: State persistence and memory
│   ├── hitl_middleware.py       # Stage B: Human-in-the-Loop middleware
│   ├── ui_gradio.py             # Stage C: Web UI with Gradio
│   └── demo_hitl_simple.py      # Demo: Non-interactive HITL workflow
├── checkpoints/                 # Session state storage (auto-created)
│   ├── *_checkpoint.json        # Execution state
│   ├── *_sources.json           # Discovered sources
│   └── *_approval.json          # User approval decisions
├── .env                         # API keys (DO NOT commit)
├── .env.example                 # Template for environment variables
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

---

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/langchain-ai-research.git
cd langchain-ai-research
```

### 2. Create a Virtual Environment

**On Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Key Dependencies:**
* `langchain==0.3.0` - AI Agent framework
* `langchain-groq==0.3.0` - Groq LLM integration
* `langchain-community==0.3.0` - Community tools (Tavily)
* `tavily-python==0.3.0` - Web search API
* `gradio>=6.9.0` - Web UI framework
* `python-dotenv==1.0.0` - Environment variable management


---

## 🔑 Environment Variables

Create a `.env` file in the project root:

```env
# Groq API (LLM provider)
GROQ_API_KEY=your_groq_api_key_here

# Tavily Search API (web search tool)
TAVILY_API_KEY=your_tavily_api_key_here

# Agent Configuration
MODEL_NAME=mixtral-8x7b-32768
TAVILY_MAX_RESULTS=5
```

**Getting API Keys:**

1. **Groq API Key:**
   - Visit https://console.groq.com
   - Sign up for a free account
   - Create API key in the console
   - Copy and paste into `.env`

2. **Tavily API Key:**
   - Visit https://tavily.com
   - Sign up for a free account
   - Get API key from dashboard
   - Copy and paste into `.env`

**⚠️ Security Note:** Never commit `.env` file to version control. Use `.env.example` as a template.

---

## ▶️ Running the Application

### Run the Gradio Web UI (Stage C - Recommended)

```bash
python src/ui_gradio.py
```

Then open your browser to: **http://127.0.0.1:7862**

**UI Features:**
- 🆕 **New Research Tab:** Enter a topic, review sources, approve/reject, save
- 📂 **Session History Tab:** Load and review previous research sessions
- 📖 **Help Tab:** Documentation and architecture information

### Run the Basic Agent (Stage A)

```bash
python src/agent.py
```

Simple command-line interface for testing the agent.

### Run the HITL Demo (Stage B)

```bash
python src/demo_hitl_simple.py
```

Non-interactive demonstration of the Human-in-the-Loop workflow with checkpoint creation.

### Workflow

1. **Enter Research Topic** → Agent searches the web
2. **Review Sources** → Sources are displayed with relevance scores
3. **Approve/Reject** → Select which sources to keep
4. **Save Session** → Results are saved to `checkpoints/` directory
5. **View History** → Load and review previous sessions



---

## 🔄 Agent Workflow

### Step 1 – User Defines a Topic

Example:

```text
Artificial Intelligence in Education
```

### Step 2 – Autonomous Web Search

The Agent independently decides which search queries to perform and uses Tavily to retrieve relevant information.

### Step 3 – Source Collection

The Agent gathers multiple relevant sources, such as:

* Research papers
* Articles
* Industry reports
* Technical blogs

### Step 4 – Human-In-The-Loop Approval

The collected sources are presented to the user for review.

Example:

```text
✓ Research Paper A
✓ Industry Report B
✗ Blog Post C
✓ Academic Article D
```

Only approved sources are used in the next stage.

### Step 5 – Initial Summary Generation

The Agent generates a concise summary based solely on the approved sources.

---

## 💾 Checkpointer

The Checkpointer is responsible for preserving the Agent's state throughout the workflow.

Stored information may include:

* Conversation history
* Search results
* User decisions
* Agent execution state

This allows the workflow to resume from the last saved state if needed.

---

## 💬 Example Questions

The Agent can assist with research-oriented topics such as:

### Technology

```text
Collect sources about AI Agents
```

```text
Find information about Retrieval-Augmented Generation (RAG)
```

```text
Research the future of autonomous vehicles
```

### Education

```text
How is artificial intelligence being used in education?
```

```text
Collect sources about personalized learning
```

### Business

```text
Research current remote work trends
```

```text
Collect information about digital transformation strategies
```

### Science

```text
Research renewable energy technologies
```

```text
Find sources about climate change impacts
```


---

## 🎓 Educational Purpose

This project was developed as part of a LangChain learning exercise and demonstrates practical experience with:

* AI Agent Development
* Tool Integration
* State Management
* Human-In-The-Loop Systems
* Modern AI Engineering Practices
