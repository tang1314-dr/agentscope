# -*- coding: utf-8 -*-
"""
Platform Workflow Example (Dynamic Routing Approach)
This script demonstrates how to implement a Dynamic Router that selects agents
based on their AgentCard descriptions, without hardcoding intent rules.
"""
import asyncio
import os
import json
from typing import List, Dict

from agentscope.agent import AgentBase, UserAgent, A2AAgent
from agentscope.message import Msg
from agentscope.model import DashScopeChatModel
from agent_cards import get_recruiter_card, get_comp_ben_card
from a2a.types import AgentCard

# =============================================================================
# 1. 动态路由智能体 (Dynamic Router Agent)
# 核心思想：输入用户问题 + 候选Agent列表 -> 输出目标Agent名称
# =============================================================================
class DynamicRouterAgent(AgentBase):
    def __init__(self, model, agent_cards: List[AgentCard]):
        super().__init__(name="Router", use_memory=False)
        self.model = model
        self.agent_cards = agent_cards
        
        # 动态构建 Prompt
        self.candidates_info = ""
        for card in agent_cards:
            self.candidates_info += f"- Name: {card.name}\n  Description: {card.description}\n"
            
        self.sys_prompt = (
            "You are a routing assistant. Select the most appropriate agent to handle the user's query.\n"
            "Available Agents:\n"
            f"{self.candidates_info}\n"
            "You MUST return ONLY the exact 'Name' of the selected agent.\n"
            "If no agent is suitable, return 'None'."
        )

    def reply(self, x: Msg = None) -> Msg:
        # 1. Construct Prompt
        prompt = [
            {"role": "system", "content": self.sys_prompt},
            {"role": "user", "content": f"Query: {x.content}"}
        ]
        
        # 2. Call Model
        response = self.model(prompt)
        
        # 3. Clean Output
        selected_name = response.text.strip().strip("'").strip('"')
        
        return Msg(name=self.name, content=selected_name, role="assistant")

# =============================================================================
# 2. 平台主流程
# =============================================================================
async def main():
    # --- 初始化模型 ---
    model = DashScopeChatModel(
        model_name="qwen-max",
        api_key=os.getenv("DASHSCOPE_API_KEY"),
    )

    # --- 准备 A2A Agent ---
    # 在实际场景中，这些 Card 可能来自于“服务发现”(Service Discovery) 模块
    recruiter_card = get_recruiter_card(port=8001)
    comp_ben_card = get_comp_ben_card(port=8002)
    
    # 建立映射表: Name -> Agent Client
    agent_map: Dict[str, A2AAgent] = {
        recruiter_card.name: A2AAgent(agent_card=recruiter_card),
        comp_ben_card.name: A2AAgent(agent_card=comp_ben_card)
    }
    
    # --- 初始化 Router ---
    # Router 只需要知道 Card 信息，不需要持有连接
    router_agent = DynamicRouterAgent(model=model, agent_cards=[recruiter_card, comp_ben_card])
    
    user_agent = UserAgent()

    print("Dynamic Platform Started. Type 'exit' to quit.")
    print(f"Registered Agents: {list(agent_map.keys())}")
    
    msg = None
    while True:
        msg = await user_agent(msg)
        if msg.content == "exit":
            break
            
        # 1. 动态路由决策
        decision_msg = router_agent(msg)
        target_name = decision_msg.content
        
        print(f"\n[Router] Selected: {target_name}")

        # 2. 动态分发
        if target_name in agent_map:
            target_agent = agent_map[target_name]
            msg = await target_agent(msg)
        else:
            print("[System] No suitable agent found or fallback to chat.")
            msg = Msg(name="System", content="抱歉，我没有找到合适的专家来处理您的问题。", role="assistant")

if __name__ == "__main__":
    asyncio.run(main())
