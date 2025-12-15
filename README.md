<div align="center">

# 🛍️ ProdX-AAS

### Product X - Agent Automatic Search

**An AI-Powered Multi-Agent System for Intelligent Product Research & Procurement**

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)

<br/>

![ProdX-AAS Demo](client/assets/image.png)

</div>

---

## 📋 Overview

**ProdX-AAS** is an intelligent multi-agent system that revolutionizes product research and procurement. Powered by advanced AI agents, it automatically searches products across multiple online marketplaces, analyzes prices and market trends, generates comprehensive HTML reports, and presents insights through an interactive web application.

### 🎯 Key Features

- 🤖 **Multi-Agent Architecture** - Specialized AI agents working in harmony
- 🔍 **Intelligent Search** - Automated query generation and web scraping
- 📊 **Market Analysis** - Price comparison and market insights
- 📄 **Professional Reports** - Auto-generated HTML procurement reports
- 🌐 **Interactive Frontend** - User-friendly web interface for exploration
- ⚡ **Real-time Processing** - Fast and efficient data retrieval

---

## 🏗️ Architecture

```
ProdX-AAS/
├── client/                          # Frontend Application
│   ├── ai_html_reports/            # Generated AI reports
│   ├── app.py                      # Client application
│   ├── config.json                 # Configuration
│   ├── index.html                  # Main interface
│   └── req.txt                     # Client dependencies
│
└── server/                          # Backend Server
    └── src/
        ├── agents/                  # AI Agent System
        │   ├── QueriesGeneratorAgent.py    # Query generation
        │   ├── SearchEngineAgent.py        # Web search
        │   ├── ScraperAgent.py            # Data scraping
        │   └── ReportGeneratorAgent.py     # Report creation
        │
        ├── controllers/             # Business Logic
        │   └── llm.py              # LLM Controller
        │
        ├── models/                  # Data Models
        │   ├── all_templates/      # Agent templates
        │   └── schemas/            # Request/Response schemas
        │
        ├── helpers/                 # Utilities
        │   └── config.py           # Configuration helper
        │
        ├── notebook/               # Development Notebooks
        │   └── AI_Agent.ipynb
        │
        ├── main.py                 # Server entry point
        └── requirements.txt        # Server dependencies
```

---

## 🧠 Multi-Agent System

The system employs four specialized AI agents that collaborate to deliver comprehensive product research:

### 1. 🔎 Queries Generator Agent
Generates optimized search queries based on user requirements and product specifications.

### 2. 🌐 Search Engine Agent
Performs intelligent web searches across multiple marketplaces and data sources.

### 3. 🕷️ Scraper Agent
Extracts structured product data, prices, and specifications from web pages.

### 4. 📝 Report Generator Agent
Synthesizes collected data into professional HTML procurement reports.

---

## 🛠️ Tech Stack

### Backend
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white)

### AI & Machine Learning
![OpenAI](https://img.shields.io/badge/OpenAI-412991?style=for-the-badge&logo=openai&logoColor=white)
![CrewAI](https://img.shields.io/badge/CrewAI-FF6B6B?style=for-the-badge&logo=ai&logoColor=white)

### Frontend
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)

### Development Tools
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)
![Git](https://img.shields.io/badge/Git-F05032?style=for-the-badge&logo=git&logoColor=white)

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip package manager
- API keys for LLM services (OpenAI, etc.)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/3bdelmoemn/ProdX-AAS.git
   cd ProdX-AAS
   ```

2. **Set up the Server**
   ```bash
   cd server/src
   
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   
   # Configure environment variables
   cp .env.example .env
   # Edit .env with your API keys and configuration
   ```



## 💻 Usage

### Starting the Server

```bash
cd server/src
uvicorn main:app --reload --port 8000
```

The server will start at `http://localhost:8000`

### Running the Client

```bash
cd client
python app.py
```

Open your browser and navigate to `http://localhost:5000` (or the configured port)

### API Documentation

Once the server is running, access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## 📊 Workflow

```mermaid
graph LR
    A[User Input] --> B[Queries Generator]
    B --> C[Search Engine Agent]
    C --> D[Scraper Agent]
    D --> E[Data Processing]
    E --> F[Report Generator]
    F --> G[HTML Report]
    G --> H[Frontend Display]
```

1. **User Input** - Enter product requirements and specifications
2. **Query Generation** - AI generates optimized search queries
3. **Web Search** - Multi-source search across marketplaces
4. **Data Scraping** - Extract structured product information
5. **Analysis** - Process and analyze collected data
6. **Report Generation** - Create comprehensive HTML reports
7. **Presentation** - Display results in interactive interface

---

### Jupyter Notebook

Explore the AI agent system interactively:

```bash
cd server/src/notebook
jupyter notebook AI_Agent.ipynb
```

---

## 📁 Key Files

| File | Description |
|------|-------------|
| `server/src/main.py` | Server entry point and API routes |
| `server/src/controllers/llm.py` | LLM integration and control |
| `server/src/agents/*.py` | Individual agent implementations |
| `client/app.py` | Frontend application server |
| `client/index.html` | Main user interface |

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENCE) file for details.

---



## 🙏 Acknowledgments

- OpenAI for GPT models
- CrewAI framework
- FastAPI framework
- All contributors and supporters

---


</div>