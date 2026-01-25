# -*- coding: utf-8 -*-
"""
HR 智能体架构示例：单体 vs 多智能体分发
展示如何使用 "Router (分发者)" 模式来协调多个专项 Agent。
"""
import agentscope
from agentscope.agent import ReActAgent
from agentscope.message import Msg
from agentscope.service import ServiceResponse

# =============================================================================
# 1. 定义专项 Agent (Specialized Agents)
# 每个 Agent 专注于一个垂直领域，拥有独立的 Prompt 和 Tools
# =============================================================================

# 模拟：招聘专家 (只负责简历筛选、候选人评估)
# 实际场景中，这里会配置相关的工具，如 read_resume, score_candidate 等
recruitment_agent = ReActAgent(
    name="Recruiter",
    sys_prompt="你是招聘专家。你的职责是筛选简历和评估候选人。不要回答与招聘无关的问题。",
    model=None, # 实际需配置 model
)

# 模拟：薪酬福利专家 (只负责社保、公积金、薪资问题)
# 实际场景中，这里会配置 query_salary_policy, calculate_tax 等工具
comp_ben_agent = ReActAgent(
    name="CompBen",
    sys_prompt="你是薪酬福利专家。负责解答社保、公积金和薪资政策问题。",
    model=None, # 实际需配置 model
)

# =============================================================================
# 2. 定义分发工具 (Dispatch Tools)
# 这些工具是 Router Agent 的"手"，用来把任务转交给专项 Agent
# =============================================================================

def consult_recruitment(query: str) -> ServiceResponse:
    """
    咨询招聘相关问题，如简历筛选、面试安排等。
    
    Args:
        query (str): 具体的问题描述
    """
    # 构造消息
    msg = Msg(name="user", content=query, role="user")
    
    # 调用子 Agent
    # 注意：这里是同步调用，实际生产中可能需要异步或流式处理
    response = recruitment_agent(msg)
    
    # 返回子 Agent 的回答作为工具执行结果
    return ServiceResponse(
        status=ServiceResponse.SUCCESS,
        content=response.content
    )

def consult_policy(query: str) -> ServiceResponse:
    """
    咨询公司政策、薪酬福利、社保公积金等问题。
    
    Args:
        query (str): 具体的问题描述
    """
    msg = Msg(name="user", content=query, role="user")
    response = comp_ben_agent(msg)
    return ServiceResponse(
        status=ServiceResponse.SUCCESS,
        content=response.content
    )

# =============================================================================
# 3. 定义总控 Agent (Router / Dispatcher)
# 它的任务不是回答问题，而是"识别意图"并"调用正确的专家"
# =============================================================================

def main():
    # 初始化 Router
    hr_router = ReActAgent(
        name="HR_Router",
        sys_prompt=(
            "你是一个 HR 总控助手。你不仅能陪聊，还能处理专业事务。"
            "如果是闲聊，请直接回复。"
            "如果是专业问题（招聘或薪酬），请务必调用对应的工具进行咨询，不要自己瞎编。"
        ),
        model=None, # 实际需配置 model
        verbose=True
    )
    
    # 注册分发工具
    # LLM 会根据工具的 docstring (函数注释) 来判断意图
    hr_router.toolkit.register_tool_function(consult_recruitment)
    hr_router.toolkit.register_tool_function(consult_policy)

    # =========================================================
    # 模拟运行流程
    # =========================================================
    print("场景 1: 用户问薪资 -> Router 识别意图 -> 调用 consult_policy -> CompBen Agent 回答")
    msg1 = Msg("user", "我想问一下在这个级别公积金是按多少比例交的？", role="user")
    # hr_router(msg1) 
    
    print("\n场景 2: 用户问简历 -> Router 识别意图 -> 调用 consult_recruitment -> Recruiter Agent 回答")
    msg2 = Msg("user", "帮我看看这个候选人的简历符合 P7 标准吗？", role="user")
    # hr_router(msg2)

if __name__ == "__main__":
    main()
