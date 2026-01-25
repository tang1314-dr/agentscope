'''
Author: tangwb liaoningtwb@163.com
Date: 2026-01-25 14:30:32
LastEditors: tangwb liaoningtwb@163.com
LastEditTime: 2026-01-25 16:55:46
FilePath: /agentscope/examples/a2a_platform/platform_workflow.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
'''
# -*- coding: utf-8 -*-
"""
Platform Workflow Example (Non-Tool Approach)
This script demonstrates how to use AgentScope's workflow capabilities (Pipeline/Python Code)
to orchestrate multiple A2A agents, instead of using the "Tool Use" pattern.

Here, the "Platform" acts as a Manager that explicitly routes messages.
"""
import asyncio
import os
from agentscope.agent import AgentBase, UserAgent, A2AAgent
from agentscope.message import Msg
from agentscope.model import DashScopeChatModel
from agentscope.formatter import DashScopeChatFormatter
from agent_cards import get_recruiter_card, get_comp_ben_card

# =============================================================================
# 1. 定义路由智能体 (Router Agent)
# 它的任务不是回答问题，而是做"分类" (Classification)
# =============================================================================
class RouterAgent(AgentBase):
    def __init__(self, model):
        super().__init__(name="Router", use_memory=False)
        self.model = model
        self.sys_prompt = (
            "你是一个意图识别专家。请分析用户的输入，并返回应该由哪个专家来处理。\n"
            "可选的专家有：\n"
            "1. RECRUITER - 负责招聘、简历、面试\n"
            "2. COMPBEN - 负责薪酬、社保、公积金\n"
            "3. CHAT - 普通闲聊\n"
            "\n"
            "请只返回分类标签（RECRUITER / COMPBEN / CHAT），不要包含其他文字。"
        )

    def reply(self, x: Msg = None) -> Msg:
        # 构造 prompt
        prompt = [
            {"role": "system", "content": self.sys_prompt},
            {"role": "user", "content": x.content}
        ]
        # 调用模型
        response = self.model(prompt)
        # 返回结果
        return Msg(name=self.name, content=response.text, role="assistant")

# =============================================================================
# 2. 平台主流程 (Platform Orchestration)
# 这里使用 Python 代码逻辑来连接各个 Agent，而不是让 LLM 自己去调用工具
# =============================================================================
async def main():
    # --- 初始化模型 ---
    model = DashScopeChatModel(
        model_name="qwen-max",
        api_key=os.getenv("DASHSCOPE_API_KEY"),
    )

    # --- 初始化各个 Agent ---
    user_agent = UserAgent()
    router_agent = RouterAgent(model=model)
    
    # 连接远程 A2A Agent (即各个子能体)
    # 它们被封装为本地的 A2AAgent 对象，调用方式和本地 Agent 一样
    recruiter = A2AAgent(agent_card=get_recruiter_card(port=8001))
    compben = A2AAgent(agent_card=get_comp_ben_card(port=8002))

    print("Platform Workflow Started. Type 'exit' to quit.")
    
    msg = None
    while True:
        # 1. 获取用户输入
        msg = await user_agent(msg)
        if msg.content == "exit":
            break
            
        # 2. 路由判断 (Router Decide)
        # 平台显式调用 Router 询问去向
        intent_msg = router_agent(msg)
        intent = intent_msg.content.strip().upper()
        
        print(f"\n[Platform] Router decision: {intent}")

        # 3. 分发执行 (Dispatch)
        # 根据 Router 的判断，平台决定把消息传给谁
        if "RECRUITER" in intent:
            # 转发给招聘专家
            # 注意：这里直接把用户的 msg 传给 recruiter
            msg = await recruiter(msg)
        elif "COMPBEN" in intent:
            # 转发给薪酬专家
            msg = await compben(msg)
        else:
            # 默认为闲聊，由 Router 或专门的 ChatBot 回复
            # 这里简单处理，让 Router 再生成一句回复 (或者有一个专门的 ChatAgent)
            msg = Msg(name="System", content="我是平台助手，请问有什么可以帮您？(您可以询问招聘或薪酬问题)", role="assistant")
            print(f"System: {msg.content}")

if __name__ == "__main__":
    asyncio.run(main())
