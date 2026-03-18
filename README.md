<<<<<<< HEAD
# google-adk-agent
=======
# Enterprise Research Agent System (google-adk-project)

Welcome to the **Enterprise Research Agent System**, a multi-agent application powered by the Agent Development Kit (ADK) and FastAPI.

## Project Structure

This project follows a modular, agent-centric architecture:

- `src/google_adk_project/main.py`: The entry point for the application, exposing the ADK agent logic through FastAPI.
- `src/google_adk_project/agents/`: Contains the agent definitions:
  - `host_agent.py`: Orchestrates tasks and delegates work among other agents.
  - `researcher.py`: Gathers context, searches the web/internal documents, and structures raw data.
  - `writer.py`: Synthesizes data provided by the researcher and generates finalized reports.
- `src/google_adk_project/tools/`: Custom tools that agents can utilize:
  - `database.py`: Database interaction and query tool.
  - `search_tools.py`: Search capabilities for the researcher agent.
- `src/google_adk_project/shared/`: Shared components:
  - `config.py`: Configuration management, heavily leveraging `pydantic-settings`.
  - `schemas.py`: Shared Pydantic data models for structured LLM inputs and outputs.
- `tests/`: Extensive test suite covering unit tests for agents and tools, as well as an `eval_cases.json` suite for LLM output evaluation.
- `data/`: Local storage for data assets.

## Requirements

- **Python 3.12+**
- **uv**: Utilized as the primary, ultra-fast dependency manager.

## Getting Started

1. **Install Dependencies**: 
   The project uses `uv` for package management. To install the required packages (like `google-adk`, `fastapi`, and `uvicorn`):
   ```bash
   uv sync
   ```

2. **Environment Variables**:
   Copy the example environment file `.env` (if applicable) and populate the necessary ADK or API keys:
   ```bash
   # Ensure .env is populated with required configurations
   ```

3. **Running the Application**:
   You can easily launch the agent system as a local service using the defined script:
   ```bash
   uv run start-agent
   ```
   This will execute the `start` function located in `src/google_adk_project/main.py`.

## Testing

To run the test scripts:
```bash
uv run pytest tests/
```

## Docker

A `Dockerfile` is included in the root directory. To run this project via Docker:
```bash
docker build -t google-adk-project .
docker run -p 8000:8000 google-adk-project
```
*(Adjust the ports according to your FastAPI setup)*
>>>>>>> Initial Commit
