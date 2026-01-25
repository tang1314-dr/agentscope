# -*- coding: utf-8 -*-
"""
Managed Platform Example
This script demonstrates how to:
1. Use AgentRegistry to manage agents (Create/Update/Version)
2. Dynamically load agents from the Registry to run them
"""
import asyncio
import os
from typing import Dict

from agentscope.agent import ReActAgent, UserAgent, AgentBase
from agentscope.model import DashScopeChatModel
from agentscope.formatter import DashScopeChatFormatter
from agentscope.message import Msg

from agent_manager import AgentRegistry

# =============================================================================
# Helper: Agent Factory
# 根据 Registry 中的配置，动态实例化 Agent
# =============================================================================
class AgentFactory:
    def __init__(self, registry: AgentRegistry):
        self.registry = registry
        # 预定义一些模型配置 (实际场景中可能也需要从配置加载)
        self.models = {
            "qwen-max": DashScopeChatModel(
                model_name="qwen-max",
                api_key=os.getenv("DASHSCOPE_API_KEY"),
            ),
            "qwen-plus": DashScopeChatModel(
                model_name="qwen-plus",
                api_key=os.getenv("DASHSCOPE_API_KEY"),
            )
        }

    def load_agent(self, agent_id: str) -> AgentBase:
        """Instantiate an agent based on its active version."""
        metadata = self.registry.get_agent(agent_id)
        if not metadata:
            raise ValueError(f"Agent {agent_id} not found")
            
        version = metadata.get_active_version()
        if not version:
            raise ValueError(f"Agent {metadata.name} has no active version")
            
        print(f"Loading Agent: {metadata.name} (Version: {version.version_id})")
        
        # Instantiate ReActAgent
        agent = ReActAgent(
            name=metadata.name,
            sys_prompt=version.sys_prompt,
            model=self.models.get(version.model_config_name),
            formatter=DashScopeChatFormatter(),
            # TODO: Load tools based on version.tools list
        )
        return agent

# =============================================================================
# Main Workflow
# =============================================================================
async def main():
    # 1. Initialize Registry
    registry = AgentRegistry("my_agents.json")
    
    # 2. Administrative Phase: Create/Update Agents
    # ---------------------------------------------
    print("--- Admin Phase: Managing Agents ---")
    
    # Check if 'Assistant' exists, if not create it
    assistant_meta = registry.get_agent_by_name("SmartAssistant")
    if not assistant_meta:
        print("Creating new agent: SmartAssistant")
        assistant_meta = registry.create_agent("SmartAssistant", "A general helper")
        
        # Version 1
        v1 = registry.create_version(
            assistant_meta.agent_id,
            sys_prompt="You are a helpful assistant. Be concise.",
            model_config="qwen-plus",
            description="Initial version"
        )
        print(f"Created Version 1: {v1.version_id}")
    else:
        print(f"Found existing agent: {assistant_meta.name}")
        
        # Simulate an update (New Version)
        # 每次运行都创建一个新版本演示 Versioning
        new_v = registry.create_version(
            assistant_meta.agent_id,
            sys_prompt=f"You are a helpful assistant. Be VERY enthusiastic! (Version {len(assistant_meta.versions) + 1})",
            model_config="qwen-max",
            description="Updated prompt version"
        )
        registry.set_active_version(assistant_meta.agent_id, new_v.version_id)
        print(f"Created and Activated New Version: {new_v.version_id}")

    # 3. Runtime Phase: Load and Run
    # ------------------------------
    print("\n--- Runtime Phase: Running Agent ---")
    
    factory = AgentFactory(registry)
    
    # Load the agent (this will pull the latest active version)
    active_agent = factory.load_agent(assistant_meta.agent_id)
    
    user_agent = UserAgent()
    msg = Msg("user", "Hello! Who are you?", role="user")
    
    # Interaction
    print(f"User: {msg.content}")
    response = await active_agent(msg)
    print(f"Agent ({active_agent.name}): {response.content}")

    # 4. Rollback Demo
    # ----------------
    print("\n--- Rollback Demo ---")
    versions = list(assistant_meta.versions.values())
    if len(versions) > 1:
        old_version = versions[0]
        print(f"Rolling back to first version: {old_version.version_id}")
        registry.set_active_version(assistant_meta.agent_id, old_version.version_id)
        
        # Reload agent
        restored_agent = factory.load_agent(assistant_meta.agent_id)
        response = await restored_agent(msg)
        print(f"Agent ({restored_agent.name}): {response.content}")

if __name__ == "__main__":
    asyncio.run(main())
