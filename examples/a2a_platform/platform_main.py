# -*- coding: utf-8 -*-
"""
Platform (Router) for A2A platform example.
This script acts as the central hub that routes user queries to specialized A2A agents.
"""
import asyncio
import os
from agentscope.agent import ReActAgent, A2AAgent, UserAgent
from agentscope.message import Msg
from agentscope.model import DashScopeChatModel
from agentscope.formatter import DashScopeChatFormatter
from agent_cards import get_recruiter_card, get_comp_ben_card

async def main():
    # 1. Initialize Connection to Sub-Agents (A2A Clients)
    # Note: These agents must be running separately (see sub_agent_server.py)
    
    # Recruiter Client
    recruiter_card = get_recruiter_card(port=8001)
    recruiter_client_agent = A2AAgent(agent_card=recruiter_card)
    
    # CompBen Client
    comp_ben_card = get_comp_ben_card(port=8002)
    comp_ben_client_agent = A2AAgent(agent_card=comp_ben_card)

    # 2. Define Dispatch Tools
    # These tools wrap the A2A call logic
    
    async def consult_recruitment(query: str) -> str:
        """
        咨询招聘相关问题，如简历筛选、面试安排等。
        
        Args:
            query (str): 具体的问题描述
        """
        msg = Msg(name="user", content=query, role="user")
        # Call remote agent via A2A protocol
        response = await recruiter_client_agent(msg)
        return response.content

    async def consult_policy(query: str) -> str:
        """
        咨询公司政策、薪酬福利、社保公积金等问题。
        
        Args:
            query (str): 具体的问题描述
        """
        msg = Msg(name="user", content=query, role="user")
        # Call remote agent via A2A protocol
        response = await comp_ben_client_agent(msg)
        return response.content

    # 3. Initialize Router Agent
    router = ReActAgent(
        name="HR_Router",
        sys_prompt=(
            "你是一个 HR 总控助手。你不仅能陪聊，还能处理专业事务。"
            "如果是闲聊，请直接回复。"
            "如果是专业问题（招聘或薪酬），请务必调用对应的工具进行咨询，不要自己瞎编。"
        ),
        model=DashScopeChatModel(
            model_name="qwen-max",
            api_key=os.getenv("DASHSCOPE_API_KEY"),
        ),
        formatter=DashScopeChatFormatter(),
        verbose=True
    )
    
    # Register tools
    router.toolkit.register_tool_function(consult_recruitment)
    router.toolkit.register_tool_function(consult_policy)

    # 4. Run Interaction Loop
    user_agent = UserAgent()
    msg = None
    
    print("Platform started. Please ensure sub-agents are running on ports 8001 and 8002.")
    print("Type 'exit' to quit.")
    
    while True:
        msg = await user_agent(msg)
        if msg.content == "exit":
            break
        msg = await router(msg)

if __name__ == "__main__":
    asyncio.run(main())
