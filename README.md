# Modular AI Utility Hub

A local-first, web-based productivity application that provides specialized AI assistance through a curated set of tools using **Llama 3.1** on **Ollama**.

## 🚀 Features

-   **Modular Tools:** Easily extensible AI functionality defined in `config/functionalities.json`.
-   **Real-time Streaming:** AI responses stream token-by-token for immediate feedback.
-   **Local First:** All processing happens on your machine for maximum privacy.
-   **Service Monitoring:** Built-in health checks for both the FastAPI backend and Ollama.

## 🛠 Technical Stack

-   **Frontend:** Streamlit (Python UI)
-   **Backend:** FastAPI (Asynchronous Python API)
-   **HTTP Client:** HTTPX (for streaming AI responses)
-   **Package Manager:** [UV](https://github.com/astral-sh/uv)
-   **Model Runner:** Ollama (Llama 3.1)
-   **Testing:** Pytest with AsyncMock

## 🔒 Security & Privacy

-   **Local Execution:** No data leaves your machine. All AI processing is performed locally via Ollama.
-   **Statelessness:** The application does not store your inputs or AI responses on disk.
-   **Filtered Discovery:** The backend separates sensitive logic (system prompts) from the public UI.

## 🛠 Prerequisites

1.  **Python 3.12+** (Managed with `uv` recommended).
2.  **Ollama:** [Download and install Ollama](https://ollama.com/).
3.  **Llama 3.1 Model:** Run `ollama pull llama3.1` in your terminal.

## 🏃‍♂️ How to Run

### 1. Project Setup
Ensure you have the dependencies installed:
```bash
uv sync
```

### 2. Start the Backend (FastAPI)
In one terminal, run:
```bash
PYTHONPATH=. uv run python app/main.py
```
The backend will start at `http://localhost:8000`.

### 3. Start the Frontend (Streamlit)
In another terminal, run:
```bash
uv run streamlit run ui/main.py
```
The UI will open in your browser automatically.

## 🧪 Testing
Run the comprehensive test suite with:
```bash
PYTHONPATH=. uv run pytest
```

## 📂 Structure
-   `app/`: FastAPI backend and business logic.
-   `config/`: JSON configuration for AI tools.
-   `ui/`: Streamlit frontend.
-   `tests/`: Unit and integration tests.
