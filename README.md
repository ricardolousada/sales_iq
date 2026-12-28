# SalesIQ — AI-Powered Sales Intelligence

**Turn company intelligence into actionable sales opportunities with AI agents.**

SalesIQ is an AI-powered Sales Intelligence platform designed to help sales and consulting teams identify business opportunities, analyse companies, and match customer needs with relevant services and solutions.

By combining **Agentic AI, Retrieval-Augmented Generation (RAG), and intelligent knowledge retrieval**, SalesIQ aims to transform how organisations research prospects, identify business challenges, and prepare for sales conversations.

---

## 🎯 Vision

Sales teams often spend significant time researching companies, identifying potential business challenges, and connecting those challenges to their organisation's service portfolio.

SalesIQ aims to simplify this process through an AI-driven approach that:

- Analyses companies and their business context.
- Identifies potential business challenges and opportunities.
- Matches identified opportunities with relevant services.
- Generates actionable sales intelligence.
- Supports sales professionals in preparing more informed customer conversations.

## ✨ Key Capabilities

The platform is being developed around the following capabilities:

### 1. AI-Powered Company Analysis
Analyse a target company to identify relevant business context, potential challenges, strategic priorities, and opportunities.

### 2. Intelligent Service Matching
Use AI and semantic search to identify services from an organisation's portfolio that are relevant to the opportunities identified during company analysis.

### 3. RAG-Based Knowledge Retrieval
Retrieve relevant information from a service portfolio using Retrieval-Augmented Generation (RAG), helping ground AI-generated recommendations in available organisational knowledge.

### 4. Multi-Company Portfolio Management
Support different service portfolios belonging to different companies. Portfolio ingestion and retrieval are designed to be scoped by company, ensuring that the correct portfolio is used during each analysis.

### 5. Flexible Knowledge Ingestion
Support the ingestion of service portfolio information from:
- A single document containing multiple services.
- Multiple documents, potentially one document per service.
- Different document formats as supported by the ingestion pipeline.

### 6. AI-Generated Sales Intelligence
Transform research and retrieved knowledge into structured insights and potential sales opportunities.

---

## 🏗️ Conceptual Architecture

SalesIQ is designed around the following architecture:

```mermaid
flowchart TD
    A[Sales Professional] --> B[SalesIQ Interface]
    B --> C[Company Analysis]
    C --> D[AI Intelligence Agent]
    D --> E[Company Research]
    D --> F[Opportunity Identification]
    F --> G[RAG Retrieval Layer]
    H[Service Portfolio Documents] --> I[Ingestion Pipeline]
    I --> J[Embeddings and Vector Database]
    J --> G
    G --> K[Relevant Service Matching]
    K --> L[Sales Intelligence Report]
    L --> B
```

### Main Components

| Component | Responsibility |
|---|---|
| User Interface | Provides the interface for sales professionals. |
| AI Intelligence Agent | Coordinates company analysis and opportunity identification. |
| Research Layer | Gathers relevant company information. |
| Ingestion Pipeline | Processes service portfolio documents. |
| Vector Database | Stores document embeddings and searchable knowledge. |
| RAG Layer | Retrieves relevant service information based on the analysis. |
| Service Matching | Connects business opportunities with relevant services. |
| Sales Intelligence | Produces structured insights for sales teams. |

---

## 🛠️ Technology Stack

The technology stack is centred on Python and modern AI development frameworks.

| Technology | Purpose |
|---|---|
| Python | Core application development |
| OpenRouter | LLM access and model integration |
| OpenAI-compatible API | Model communication |
| GPT-OSS-120B | Open-source language model |
| Cerebras | Model inference provider |
| ChromaDB | Vector database and semantic retrieval |
| OpenAI Embeddings | Text embedding generation |
| Retrieval-Augmented Generation | Knowledge-grounded AI responses |
| Streamlit | Web application interface |
| Pydantic | Structured data validation |
| SQLite | Local application data persistence |

*The final technology list should be updated to reflect the dependencies actually used in the repository.*

---

## 📁 Project Structure

The project is organised into modular components. The structure below is illustrative and should be aligned with the current implementation.

```text
sales_iq/
│
├── agents/
│   ├── intelligence_agent.py
│   └── ...
│
├── models/
│   └── ...
│
├── services/
│   ├── ingestion.py
│   ├── retrieval.py
│   └── ...
│
├── data/
│
├── knowledge_base/
│
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11 or later (use the version supported by the project dependencies).
- Git.
- An OpenRouter API key.
- A configured model provider and model available through OpenRouter.

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/sales-iq.git
cd sales-iq
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**

```bash
.venv\Scripts\activate
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
OPENROUTER_API_KEY=your_openrouter_api_key
```

Never commit your `.env` file or expose API keys in the repository.

### 5. Run the application

If the application entry point is `app.py` and uses Streamlit:

```bash
streamlit run app.py
```

---

## 🔐 Security Considerations

- API keys and credentials must be stored in environment variables.
- Sensitive configuration files must be excluded from Git.
- Company-specific service portfolios must remain logically separated.
- Retrieval operations should always use the appropriate company context.
- Access controls should be considered when deploying the platform for multiple organisations.

---

## 🗺️ Development Roadmap

The following roadmap captures the main development priorities.

| Area | Planned capability |
|---|---|
| Company Intelligence | AI-powered company analysis |
| Service Portfolio | Replace static JSON portfolio with a vector database |
| Document Ingestion | Upload one or multiple service portfolio documents |
| Multi-Company Support | Associate portfolios with specific companies |
| RAG | Retrieve relevant services during opportunity analysis |
| Opportunity Matching | Match business challenges with portfolio capabilities |
| Sales Intelligence | Generate structured opportunity insights |
| User Experience | Improve the interface and reporting experience |

---

## 💡 Potential Use Cases

- **New Business Development:** Identify potential opportunities within target accounts.
- **Account Planning:** Discover business challenges and map them to available services.
- **Consulting Sales:** Connect customer needs with consulting capabilities.
- **Portfolio Intelligence:** Search large service portfolios using natural language.
- **Sales Preparation:** Generate insights to support customer meetings and proposals.

---

## 👨‍💻 About the Project

SalesIQ is an experimental AI development project exploring how Agentic AI and Retrieval-Augmented Generation can improve sales intelligence and business development processes.

The project is part of a broader exploration of practical AI agents and autonomous workflows, with a focus on building solutions that create measurable business value.

**Built with Python, Agentic AI, RAG and OpenRouter.**

---

## 📌 Project Status

**Status:** Under active development.

This repository documents the evolution of SalesIQ. Features and architecture may change as the project develops.

---

*SalesIQ — From company intelligence to business opportunities.*