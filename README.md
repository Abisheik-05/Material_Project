# Material Discovery Engine

A full-stack predictive synthesis and novelty-scoring platform designed for exploring and discovering novel candidate materials matching specific target properties. 

This application consists of a **FastAPI backend** (which handles synthetic material generation, property prediction, and novelty scoring against known datasets) and a **React frontend** dashboard.

## 🚀 Getting Started

### 1. Backend Setup (FastAPI)
The backend requires Python and standard data science packages (`pandas`, `numpy`, `fastapi`, `uvicorn`).

1. Open a terminal in the project root:
   ```bash
   cd d:/Mini_Project
   ```
2. Activate your virtual environment:
   ```bash
   .\venv\Scripts\activate
   ```
3. Install dependencies if you haven't already:
   ```bash
   pip install -r backend/requirements.txt
   ```
4. Start the backend server:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```
   > The backend will be live at `http://localhost:8000`
   > Interactive API docs: `http://localhost:8000/docs`

### 2. Frontend Setup (React/Vite)
The frontend uses Vite and React. Ensure you have Node.js installed.

1. Open a **new** terminal in the project root:
   ```bash
   cd d:/Mini_Project/frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   > The frontend will be live at `http://localhost:5173`

## 📂 Project Structure
```text
Mini_Project/
├── backend/
│   ├── main.py                 # FastAPI Application entry point
│   ├── models/                 # Pydantic data models
│   ├── routes/                 # API endpoint routers
│   ├── services/               # Core generation, storage, and predictor logic
│   └── data/                   # Saved JSON generation history
├── frontend/
│   ├── src/
│   │   ├── pages/              # React components (Dashboard, Results, Details)
│   │   ├── services/           # Frontend API connections
│   │   └── App.jsx             # React Router configuration
├── datasets/                   
│   └── materials.csv           # Validated dataset for novelty scoring
├── screenshots/                # Application usage evidence for reports
└── README.md
```

## 🛠️ Features
- **Target Constraint Optimization**: Map specific parameters like Bandgap and Stability to generate matching synthetic structures.
- **Novelty Scoring**: Calculates similarity/Euclidean distances against `materials.csv` to rate the uniqueness of the discovery.
- **Research Metrics Dashboard**: Automatically sums up match scores, rankings, and average performance vs requested baselines.
- **Export Capabilities**: Seamlessly export generation batches to JSON or CSV format for further analysis.
- **History Tracking**: Automatically saves queries and multi-objective outputs to a permanent backend history JSON.
