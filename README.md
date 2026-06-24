# StartupSage AI 🧠
### *The Decentralized Multi-Agent Venture Validator Platform*

StartupSage AI is a state-of-the-art multi-agent validation platform that turns raw business ideas into structured, data-driven, and investor-ready startup briefs. Built with **Streamlit**, **SQLite**, and **Google Gemini**, the platform runs a pipeline of five specialized AI agents sequentially, building a cumulative shared state to assess market potential, analyze competitors, structure strategies, project financial models, and lay down product roadmaps.

---

## 🏗️ System Architecture & Workflow

StartupSage AI is designed with a decoupled architecture. The Streamlit frontend handles user authentication and interactive visualization, while the `AgentOrchestrator` manages execution order and shared data dependencies between agents.

### High-Level System Architecture

```mermaid
graph TD
    User([User Browser]) <--> UI["Streamlit Frontend (ui/app.py)"]
    UI <--> DB[("SQLite Database (startupsage.db)")]
    UI --> Orch["Agent Orchestrator (agents/orchestrator.py)"]
    
    subgraph Multi-Agent Pipeline
        Orch --> MR["Market Research Agent"]
        Orch --> Comp["Competitor Analysis Agent"]
        Orch --> SWOT["SWOT/TOWS Agent"]
        Orch --> Fin["Financial Estimation Agent"]
        Orch --> Innov["Innovation Agent"]
    end
    
    MR -.-> SWOT
    MR -.-> Fin
    MR -.-> Innov
    Comp -.-> SWOT
    Comp -.-> Innov
    
    Orch --> RepGen["Report Generator Agent"]
    RepGen --> PDF["PDF Business Report (ReportLab)"]
    UI <--> Chat["AI Chat Advisor"]
```

### Sequential Multi-Agent Execution Flow

```mermaid
sequenceDiagram
    autonumber
    actor User as User Input
    participant Orch as Orchestrator
    participant MR as Market Research
    participant CA as Competitor Analysis
    participant SWOT as SWOT & TOWS
    participant FE as Financial Estimation
    participant IA as Innovation Roadmap
    participant DB as SQLite DB

    User->>Orch: Start Validation (Idea, Budget, Target, etc.)
    Note over Orch: Initializes shared state
    Orch->>MR: Run MarketResearchAgent(inputs)
    MR-->>Orch: Return TAM/SOM, trends, market pain points
    Orch->>CA: Run CompetitorAnalysisAgent(inputs)
    CA-->>Orch: Return Competitor Profiles & Feature Matrix
    Orch->>SWOT: Run SWOTAnalysisAgent(inputs, MR_data, CA_data)
    SWOT-->>Orch: Return SWOT Matrix & TOWS Action Plans
    Orch->>FE: Run FinancialEstimationAgent(inputs, MR_data)
    FE-->>Orch: Return Expense Breakdown, Pricing & Break-even
    Orch->>IA: Run InnovationAgent(inputs, MR_data, CA_data)
    IA-->>Orch: Return MVP Features, Value Prop & Growth Hacks
    Orch->>DB: Save Completed Validation State
    Orch-->>User: Render Dashboard Tabs & Enable Chat Advisor
```

---

## 🤖 Meet the Agents

Each agent in the pipeline focuses on a distinct domain of venture validation:

1. **Market Research Agent (`agents/market_research.py`)**: 
   Validates market trends, estimates addressable markets (TAM, SAM, SOM), and highlights target audience pain points.
2. **Competitor Analysis Agent (`agents/competitor_analysis.py`)**: 
   Researches market alternatives, compiling a structured comparison matrix detailing direct/indirect competitors, features, and key differentiators.
3. **SWOT & TOWS Agent (`agents/swot_analysis.py`)**: 
   Builds a classic 2x2 SWOT grid and expands it into actionable **TOWS strategies** (Strengths-Opportunities, Weaknesses-Opportunities, Strengths-Threats, Weaknesses-Threats).
4. **Financial Estimation Agent (`agents/financial_estimation.py`)**: 
   Synthesizes market dynamics with user budgets to recommend pricing models, estimate monthly operation costs, set sales targets, and calculate a realistic **Break-Even Point**.
5. **Innovation Roadmap Agent (`agents/innovation.py`)**: 
   Draws up a prioritized **MVP (Minimum Viable Product)** feature list (Must Have, Should Have, Could Have), designs a unique value proposition (UVP), and outlines growth hacks.
6. **Report Generator Agent (`agents/report_generator.py`)**:
   Compiles the outputs of all validation agents and constructs a beautiful, formatted multi-page PDF document featuring dynamic matplotlib financial charts.

---

## 🚀 Tech Stack

- **Frontend Interface:** Streamlit (Custom Dark/Glassmorphism theme)
- **Database Persistence:** SQLite (User auth, validation history, chat logs)
- **Core Orchestrator:** Python (Custom state-passing pipeline)
- **AI/LLM Engine:** Google Gemini API (via structured schemas & prompt chains)
- **Data & Visualization:** Pandas, NumPy, Matplotlib
- **Document Export:** ReportLab (Dynamic PDF compilation)

---

## 📥 Installation & Setup

Ensure you have **Python 3.8+** and **Git** installed on your system.

### 1. Clone the Repository
```bash
git clone https://github.com/ankitgupta62020-gif/StartupSage-AI.git
cd Capstone Project
```

### 2. Configure the Virtual Environment
Create and activate a python virtual environment:
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup Environment Variables
Create a `.env` file in the root directory based on `.env.example`:
```ini
GEMINI_API_KEY=your_gemini_api_key_here
```

### 5. Prepopulate Demo Reports (Optional)
To test the interface with pre-configured reports and dummy database entries without expending API credits:
```bash
python prepopulate_demo.py
```

### 6. Run the Application
Start the Streamlit development server:
```bash
streamlit run app.py
```
Open your browser and navigate to `http://localhost:8501`.

---

## 💻 How to Use the App

1. **Authentication**: Register a new account or log in with the prepopulated credentials (`demo_user` / `password123`).
2. **Setup API Key**: Insert your Google Gemini API Key in the sidebar (if not already set in `.env`).
3. **Submit Idea**: Navigate to **New Validation**, enter your startup name, idea description, initial budget, location, and click **Validate Venture**.
4. **Explore Insights**:
   - **Market Analysis**: View addressable market estimates and trend metrics.
   - **Competitor Matrix**: View features, strengths, and weaknesses of rivals in a clean data table.
   - **SWOT Strategy**: Review the SWOT Grid and TOWS action cards.
   - **Financial Model**: Examine the break-even chart, pricing strategy, and operating expenses.
   - **Product Roadmap**: View the MVP timeline and growth advice.
5. **Chat Advisor**: Use the chat window at the bottom of the analysis dashboard to ask follow-up questions about the specific report.
6. **Export Report**: Click **Download PDF Report** in the header to save a beautifully styled, print-ready document.

---

## 🛡️ License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
