'''
Author: tangwb liaoningtwb@163.com
Date: 2026-01-24 17:18:50
LastEditors: tangwb liaoningtwb@163.com
LastEditTime: 2026-01-25 19:59:12
FilePath: /agentscope/examples/agent/travel_agent/main.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
'''
# -*- coding: utf-8 -*-
"""The main entry point of the Travel Agent example."""
import asyncio
import os
import sys

# Add the parent directory to sys.path to import custom tools if needed
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
# Add the project root directory to sys.path to allow importing agentscope from source
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../src")))

from agentscope.agent import ReActAgent, UserAgent
from agentscope.formatter import DashScopeChatFormatter
from agentscope.memory import InMemoryMemory
from agentscope.model import DashScopeChatModel, OpenAIChatModel
from agentscope.tool import Toolkit
from agentscope.mcp import StdIOStatefulClient

# Import custom tools
from tools import (
    search_weather,
    search_flights,
    search_hotels,
    create_itinerary,
)


async def setup_model():
    """Setup the model configuration based on environment or user input."""
    api_key = os.environ.get("DASHSCOPE_API_KEY")
    if api_key:
        return DashScopeChatModel(
            api_key=api_key,
            model_name="qwen-turbo",
            stream=True,
        )
    
    print("\n⚠️  DASHSCOPE_API_KEY not found in environment variables.")
    print("You can:")
    print("1. Set DASHSCOPE_API_KEY env var and restart.")
    print("2. Enter your DashScope API Key now.")
    print("3. Press Enter to try using a local Ollama model (requires Ollama running).")
    
    try:
        user_input = input("Enter API Key or press Enter for local model: ").strip()
    except EOFError:
        user_input = ""

    if user_input:
        return DashScopeChatModel(
            api_key=user_input,
            model_name="qwen-turbo",
            stream=True,
        )
    else:
        print("Attempting to connect to local Ollama (http://localhost:11434/v1)...")
        # You might need to change the model name to match what you have pulled in Ollama
        # e.g., 'qwen2.5:7b', 'llama3', etc.
        return OpenAIChatModel(
            api_key="EMPTY",
            client_kwargs={"base_url": "http://localhost:11434/v1"},
            model_name="qwen2.5:latest", 
            stream=True,
        )


async def main() -> None:
    """The main entry point for the Travel Agent example."""
    
    # 1. Initialize Toolkit and register tools
    toolkit = Toolkit()
    toolkit.register_tool_function(search_weather)
    toolkit.register_tool_function(search_flights)
    toolkit.register_tool_function(search_hotels)
    toolkit.register_tool_function(create_itinerary)

    # Initialize and register MCP Client
    currency_mcp_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "currency_mcp.py")
    currency_mcp_client = StdIOStatefulClient(
        name="currency_mcp",
        command="python",
        args=[currency_mcp_path],
    )
    
    try:
        await currency_mcp_client.connect()
        print(f"Connected to MCP Server at {currency_mcp_path}")
        await toolkit.register_mcp_client(currency_mcp_client)
    except Exception as e:
        print(f"Failed to connect to MCP Server: {e}")
        print("Please ensure 'mcp' is installed and the server script is correct.")
        # Proceed without MCP if it fails, or exit? 
        # The user wants MCP to be effective, so we should probably warn strongly.
        
    # 2. Initialize Model
    model = await setup_model()

    # 3. Create the Travel Agent (ReAct Agent)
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

    # 4. Create User Agent
    user = UserAgent("User")

    # 5. Start the conversation loop
    msg = None
    print("\n👋 Welcome to the Travel Advisor Agent! Type 'exit' to quit.\n")
    
    try:
        while True:
            msg = await user(msg)
            if msg.get_text_content().strip().lower() == "exit":
                print("Goodbye! Have a nice trip! ✈️")
                break
                
            # The agent processes the message
            msg = await agent(msg)
    finally:
        # Close MCP Client
        if currency_mcp_client:
            await currency_mcp_client.close()


if __name__ == "__main__":
    asyncio.run(main())
