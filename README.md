# 🚀 FinAnalyser - Multi-Agent Financial Risk Analyzer

<div align="center">

![Python](https://img.shields.io/badge/Python-3.13+-blue.svg?style=flat&logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-18.x-61DAFB.svg?style=flat&logo=react&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109-009688.svg?style=flat&logo=fastapi&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-LLM-fgfgfg.svg?style=flat)
![License](https://img.shields.io/badge/License-MIT-green.svg)

**Eliminate manual financial document review with AI-powered multi-agent analysis**

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Features](#-features)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Getting Started](#-getting-started)
- [API Documentation](#-api-documentation)
- [Project Structure](#-project-structure)
- [How It Works](#-how-it-works)
- [Contributing](#-contributing)
- [License](#-license)

---

## 📖 Overview

**FinAnalyser** is an AI-powered financial document analysis tool that automates the extraction, analysis, and synthesis of complex financial reports. Built with a multi-agent architecture using LangChain principles and Groq's fast LLM inference, it dramatically reduces loan decision turnaround times.

### Problem Solved

> Commercial lending requires loan officers to read hundreds of pages of annual reports, business plans, and financial statements. This manual review process is slow, prone to human fatigue/error, and creates a massive operational bottleneck.

**Solution:** An automated pipeline where specialized AI agents collaborate to evaluate a company's financial health and output a concise decision summary.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📄 **PDF Upload** | Drag-and-drop interface for financial documents (up to 50MB) |
| 📊 **Quantitative Extraction** | Auto-extracts KPIs: Revenue, EBITDA, Net Income, Debt-to-Equity, etc. |
| ⚠️ **Risk Assessment** | Identifies qualitative risks: Legal, Operational, Market, Financial |
| 🎯 **Decision Synthesis** | Generates loan recommendation with confidence score |
| 📈 **Real-time Progress** | Live dashboard showing each agent's processing status |
| 📥 **Export Reports** | Download analysis results as text reports |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (React)                       │
│                   http://localhost:3000                     │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                          │
│                   http://localhost:8000                     │
└─────────────────────┬───────────────────────────────────────┘
                      │
        ┌─────────────┴─────────────┐
        ▼                           ▼
┌───────────────┐           ┌───────────────┐
│  PDF Parser   │           │   Groq LLM    │
│   (PyPDF2)    │           │   (Llama)     │
└───────────────┘           └───────────────┘
        │
        ▼
┌─────────────────────────────────────────────────────────────┐
│              Multi-Agent Processing Pipeline                │
├──────────────┬──────────────┬───────────────────────────────┤
│   Agent 1    │   Agent 2    │           Agent 3             │
│  Quantitative│  Qualitative │      Decision Synthesizer     │
│  Extractor   │ Risk Assessor│                               │
└──────────────┴──────────────┴───────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | React 18, Vite, Axios |
| **Backend** | FastAPI, Python 3.13+ |
| **AI/ML** | Groq (Llama 3.1), LangChain concepts |
| **PDF Processing** | PyPDF2 |
| **API Communication** | REST, JSON |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.13+
- Node.js 18+
- Groq API Key

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/FinAnalyser.git
cd FinAnalyser
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment (optional)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env and add your Groq API key:
# GROQ_API_KEY=your_groq_api_key_here

# Run the server
python -m uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

### 4. Access the Application

Open your browser and navigate to:
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

---

## 📚 API Documentation

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/analyze` | Upload PDF for analysis |
| GET | `/api/v1/health` | Health check |

### Request Example

```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -F "file=@financial_report.pdf"
```

### Response Example

```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "agent_1": {
    "kpis": {
      "revenue": 1200000.0,
      "ebitda": 210000.0,
      "net_income": 150000.0,
      "total_assets": 800000.0,
      "total_liabilities": 300000.0,
      "equity": 500000.0,
      "debt_to_equity": 0.6,
      "yoy_growth": 20.0,
      "confidence": 0.89
    },
    "processing_time": 2.5
  },
  "agent_2": {
    "risks": [
      {
        "category": "Operational",
        "description": "Supply chain dependency on single vendor",
        "severity": "high",
        "page_reference": 2
      }
    ],
    "risk_summary": "Found 3 risk factors: 3 high severity",
    "processing_time": 1.8
  },
  "agent_3": {
    "recommendation": "High Risk - Manual Review Required",
    "confidence": 0.75,
    "justification": [
      {"point": "Positive revenue growth", "weight": "positive"},
      {"point": "High-risk supply chain dependency", "weight": "negative"}
    ],
    "risk_score": 0.68,
    "processing_time": 1.2
  },
  "total_processing_time": 5.5
}
```

---

## 📁 Project Structure

```
FinAnalyser/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py           # Configuration settings
│   │   ├── models.py           # Pydantic data models
│   │   ├── chain.py            # Multi-agent orchestrator
│   │   ├── routers/
│   │   │   └── analysis.py     # API endpoints
│   │   └── services/
│   │       ├── pdf_parser.py   # PDF text extraction
│   │       └── agents/
│   │           ├── quantitative_agent.py   # Agent 1
│   │           ├── qualitative_agent.py    # Agent 2
│   │           └── synthesizer_agent.py   # Agent 3
│   ├── requirements.txt
│   └── .env                    # Environment variables
├── frontend/
│   ├── src/
│   │   ├── App.jsx             # Main React component
│   │   ├── App.css             # Styles
│   │   └── main.jsx            # Entry point
│   ├── package.json
│   └── vite.config.js
├── .gitignore
└── README.md
```

---

## 🤖 How It Works

### The Three Agents

1. **Agent 1: Quantitative Extractor**
   - Parses financial documents for balance sheets, income statements
   - Extracts hard numbers: Revenue, EBITDA, Debt-to-Equity, etc.
   - Outputs structured JSON with confidence score

2. **Agent 2: Qualitative Risk Assessor**
   - Scans narrative sections: MD&A, footnotes, legal disclosures
   - Flags risk categories: Legal, Management, Operational, Market
   - Provides severity levels and page references

3. **Agent 3: Decision Synthesizer**
   - Ingests data from Agents 1 & 2
   - Evaluates against lending criteria
   - Outputs: Recommendation + Confidence + Justification

### Processing Flow

```
User Upload → PDF Parser → Agent 1 → Agent 2 → Agent 3 → Dashboard
```

---

## 🧪 Testing

The backend ships with API and parser unit tests that stub the LLM pipeline, so no API key or network access is required:

```bash
cd backend
pip install -r requirements.txt
python -m pytest -q tests
```

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [Groq](https://groq.com/) for fast LLM inference
- [FastAPI](https://fastapi.tiangolo.com/) for the amazing backend framework
- [React](https://react.dev/) for the beautiful UI

---

<div align="center">

**Made with ❤️ for Financial Analysis**

*Automating loan decisions, one document at a time.*

</div>