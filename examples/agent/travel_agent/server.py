# -*- coding: utf-8 -*-
import os
import sys
import asyncio
import json
from typing import List

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

# Add parent directory to path to import tools
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
# Add agentscope to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../src")))

from agentscope.agent import ReActAgent, UserAgent
from agentscope.formatter import DashScopeChatFormatter
from agentscope.memory import InMemoryMemory
from agentscope.model import DashScopeChatModel, OpenAIChatModel
from agentscope.tool import Toolkit
from agentscope.mcp import StdIOStatefulClient
from agentscope.message import Msg

# Import custom tools
from tools import (
    search_weather,
    search_flights,
    search_hotels,
    create_itinerary,
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables to hold agent and client
agent = None
mcp_client = None

async def setup_agent():
    global agent, mcp_client
    
    # 1. Toolkit
    toolkit = Toolkit()
    toolkit.register_tool_function(search_weather)
    toolkit.register_tool_function(search_flights)
    toolkit.register_tool_function(search_hotels)
    toolkit.register_tool_function(create_itinerary)

    # 2. MCP Client
    currency_mcp_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "currency_mcp.py")
    mcp_client = StdIOStatefulClient(
        name="currency_mcp",
        command="python",
        args=[currency_mcp_path],
    )
    
    try:
        await mcp_client.connect()
        print(f"Connected to MCP Server at {currency_mcp_path}")
        await toolkit.register_mcp_client(mcp_client)
    except Exception as e:
        print(f"Failed to connect to MCP Server: {e}")

    # 3. Model
    api_key = os.environ.get("DASHSCOPE_API_KEY")
    if api_key:
        model = DashScopeChatModel(
            api_key=api_key,
            model_name="qwen-max",
            stream=True,
        )
    else:
        # Fallback to local Ollama
        print("Using local Ollama model (qwen2.5:latest)...")
        model = OpenAIChatModel(
            api_key="EMPTY",
            client_kwargs={"base_url": "http://localhost:11434/v1"},
            model_name="qwen2.5:latest", 
            stream=True,
        )

    # 4. Agent
    agent = ReActAgent(
        name="TravelAdvisor",
        sys_prompt=(
            "You are a professional Travel Advisor named 'TravelAdvisor'. "
            "Your goal is to help users plan their trips by providing weather info, "
            "searching for flights and hotels, creating itineraries, and converting currencies. "
            "Always be polite and helpful. "
            "Use the available tools when necessary to provide accurate information."
        ),
        model=model,
        formatter=DashScopeChatFormatter(),
        toolkit=toolkit,
        memory=InMemoryMemory(),
    )

@app.on_event("startup")
async def startup_event():
    await setup_agent()

@app.on_event("shutdown")
async def shutdown_event():
    if mcp_client:
        await mcp_client.close()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    # Create a user agent for this session (optional, mostly for structure)
    user_agent = UserAgent("User")
    
    try:
        while True:
            data = await websocket.receive_text()
            user_input = json.loads(data)
            content = user_input.get("content", "")
            
            if not content:
                continue

            # Create message object
            msg = Msg(name="User", content=content, role="user")
            
            # Send processing status?
            # await websocket.send_json({"type": "status", "content": "Thinking..."})

            # Get response from agent
            # ReActAgent returns the last message
            response_msg = await agent(msg)
            
            # Send response back
            await websocket.send_json({
                "role": response_msg.role,
                "content": response_msg.content,
                "name": response_msg.name
            })
            
    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        print(f"Error: {e}")
        await websocket.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
