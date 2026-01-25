<!--
 * @Author: tangwb liaoningtwb@163.com
 * @Date: 2026-01-24 17:19:00
 * @LastEditors: tangwb liaoningtwb@163.com
 * @LastEditTime: 2026-01-25 15:00:00
 * @FilePath: /agentscope/examples/agent/travel_agent/README.md
 * @Description: Travel Agent Example
-->
# Travel Agent Example

This example demonstrates how to build a Travel Agent using **AgentScope**.
The agent is capable of searching for weather, flights, hotels, creating itineraries using simulated tools, and converting currencies using an **MCP (Model Context Protocol)** server.

## Features

- **Role**: Professional Travel Advisor.
- **Capabilities**:
    - **Memory**: Remembers conversation context within the session.
    - **Tools**:
        - `search_weather`: Get weather forecasts.
        - `search_flights`: Find flight options.
        - `search_hotels`: Find hotel accommodations.
        - `create_itinerary`: Generate travel plans.
    - **MCP Integration**:
        - `currency_mcp`: A local MCP server for currency conversion.
    - **Web Interface**:
        - A beautiful chat interface built with **Vue 3 + TypeScript + Vite**.
- **Framework**: Uses `ReActAgent` for reasoning and tool usage.

## Prerequisites

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Model Configuration**:
    The agent supports **DashScope (Qwen)** or a **Local Model (e.g., Ollama)**.

    - **Option A: Use DashScope (Recommended)**
      Set your API Key in the environment variable:
      ```bash
      export DASHSCOPE_API_KEY="your-api-key-here"
      ```

    - **Option B: Use Local Model (e.g., Ollama)**
      Ensure you have [Ollama](https://ollama.com/) running with an OpenAI-compatible endpoint (default `http://localhost:11434/v1`).
      Pull a model (e.g., `qwen2.5`):
      ```bash
      ollama run qwen2.5
      ```
      If no API key is found, the script will prompt you or attempt to connect to the local model.

## How to Run

### Command Line Interface (CLI)

Run the following command in your terminal:

```bash
python main.py
```

### Web Interface

1.  **Start the Backend**:
    ```bash
    python server.py
    ```
    The server runs on `http://localhost:8000`.

2.  **Start the Frontend**:
    Open a new terminal, navigate to the `web` directory, and run:
    ```bash
    cd web
    npm install
    npm run dev
    ```
    Open the browser at `http://localhost:5173`.

## Example Conversation

```text
User: I want to go to Paris next week. Can you check the weather for me?
TravelAdvisor: Sure! What date exactly are you planning to go?
User: 2023-10-25.
TravelAdvisor: The weather in Paris on 2023-10-25 is Sunny, 25°C.
User: Great! Can you find me a flight from New York to Paris on that day?
...
User: How much is 100 USD in EUR?
TravelAdvisor: (Uses currency_mcp tool) 100 USD is approximately 92.00 EUR.
```

## File Structure

- `main.py`: CLI entry point.
- `server.py`: FastAPI server for the Web UI.
- `web/`: Frontend project (Vue 3 + Vite).
- `currency_mcp.py`: MCP server for currency exchange.
- `tools.py`: Mock tool implementations.
- `requirements.txt`: Python dependencies.
