# fastapi-ai-client — Standalone AI Provider & Tools Demo

## What is this?
A minimal, standalone reference demonstrating how to talk to multiple AI model providers (OpenAI, OpenRouter, Kilo, Gemini, LM Studio, Ollama) through a single OpenAI-compatible abstraction, and how to build an agentic "tool-calling" chat using a provider-neutral tool registry. 

The backend is built with FastAPI + HTTPX; the frontend is a React + Vite + TypeScript app using Bootstrap 5. 
Demo tools are intentionally generic (a calculator and a random-greeting generator) so the focus remains entirely on the provider/tool communication architecture, not domain logic. All AI configuration is stored in the browser (`localStorage`) — there is no backend database or authorization required.

## How to use it
1. **Setup Development Environment (Windows)**:
   Run the PowerShell script from the root directory to create the backend virtual environment, activate it, and install all python and node dependencies:
   ```powershell
   .\setup_dev_env.ps1
   ```

2. **Run in Development Mode (Auto-Reload)**:
   Start the backend (`uvicorn` reload mode on port 8000) and frontend (`vite dev` on port 5173) in separate terminal sessions:
   ```cmd
   .\run_dev.bat
   ```

3. **Run in Production Mode (Built Preview)**:
   Build the frontend client, and serve it via Vite preview alongside the stable backend:
   ```cmd
   .\run.bat
   ```

4. **Run Unit Tests**:
   Run all backend and frontend unit tests:
   ```cmd
   .\run_tests.bat
   ```

5. **Build and Verify Frontend Compilation**:
   Verify that all frontend files compile and package successfully:
   ```cmd
   .\build_front_end.bat
   ```

6. **Manual Run / Cross-Platform (macOS/Linux)**:
   * **Backend**:
     ```bash
     cd backend
     python -m venv venv
     source venv/bin/activate
     pip install -r requirements.txt
     uvicorn main:app --reload --port 8000
     ```
   * **Frontend**:
     ```bash
     cd frontend
     npm install
     npm run dev
     ```

5. **Interface Walkthrough**:
   * Open `http://localhost:5173` to view the UI.
   * Go to **/setup**: Pick a provider, enter an API key (or base URL for local LM Studio / Ollama), fetch and filter models by name, toggle search, set a thinking level, test your connection, and click **Save Config**.
   * Go to **/chat**: Chat with the model. Try asking "Calculate 15% of 240" or "Greet me in pirate style, my name is Sam" to see tool calls rendered dynamically as premium UI artifacts.

## How to integrate it
* **Backend**: Copy the `backend/ai_service.py` file and the `backend/ai_tools/` directory into your FastAPI app. Register your own tools in `ai_tools/tools.py` using:
  ```python
  registry.register(ToolManifestEntry(...), executor=...)
  ```
  The agentic loop in `get_ai_chat_stream` is completely provider-neutral and will work with any OpenAI-compatible provider.
* **Frontend**: Port `frontend/src/api/client.ts` (SSE parser) and `frontend/src/storage/config.ts` (localStorage helpers) to your React project. The SSE frame contract (`progress | content | artifact | error | metadata | done`) is provider-agnostic.
* **Add a Provider**: Add a new `elif provider.lower() == "new-provider":` branch in `get_ai_response` and `get_ai_chat_stream` in `ai_service.py` and map requests/responses to the standard OpenAI chat structure.
* **Add a Tool**: Declare and register it in `ai_tools/tools.py`. Returning an `artifact_type` will automatically bubble up to the SSE loop and render as a custom visual artifact in the frontend.

# Disclaimer

This project was built and implemented through various AI agents and tools. In the end "agy" (anti-gravity CLI) extracted and fixed a demo project presented here, and vscode-github-copilot assisted in creating further documentation (using Tencent Hy3 model through open-router).

This project was extracted from a private project that isn't public on GitHub.

## License
Released under the MIT License. Provided "AS IS", without warranty of any kind. See `LICENSE` for details.
