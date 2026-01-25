'''
Author: tangwb liaoningtwb@163.com
Date: 2026-01-25 14:10:19
LastEditors: tangwb liaoningtwb@163.com
LastEditTime: 2026-01-25 14:10:20
FilePath: /agentscope/examples/plan_tool_integration.py
Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
'''
# -*- coding: utf-8 -*-
"""
这是一个演示示例，展示 ReActAgent 如何同时使用 "Plan工具" 和 "普通业务工具"。
"""
import agentscope
from agentscope.agent import ReActAgent
from agentscope.plan import PlanNotebook
from agentscope.service import ServiceResponse

# 1. 定义一些普通的业务工具 (Execution Tools)
def check_weather(city: str) -> ServiceResponse:
    """
    查询指定城市的天气。
    
    Args:
        city (str): 城市名称
    """
    # 模拟返回结果
    return ServiceResponse(
        status=ServiceResponse.SUCCESS,
        content=f"{city} 的天气是 晴天, 25度"
    )

def book_flight(origin: str, destination: str) -> ServiceResponse:
    """
    预订从出发地到目的地的机票。
    
    Args:
        origin (str): 出发地
        destination (str): 目的地
    """
    return ServiceResponse(
        status=ServiceResponse.SUCCESS,
        content=f"已预订从 {origin} 到 {destination} 的航班"
    )

def main():
    # 2. 初始化 PlanNotebook (管理类工具)
    # 这会引入 create_plan, finish_subtask, update_subtask_state 等工具
    plan_notebook = PlanNotebook()

    # 3. 初始化 Agent
    # 注意：我们不需要显式把 plan_notebook 的工具加到 list 中，
    # 只需要把 plan_notebook 实例传给 ReActAgent，它会自动注册。
    agent = ReActAgent(
        name="TravelAgent",
        sys_prompt="你是一个旅行助手，请先制定计划，然后一步步执行。",
        model=None, # 这里仅作演示，实际运行需要配置真实的 ModelConfig
        formatter=None, # 实际运行需要 Formatter
        # 注册业务工具
        toolkit=None, 
        # 启用 Plan 能力
        plan_notebook=plan_notebook,
        verbose=True
    )
    
    # 手动注册业务工具
    agent.toolkit.register_tool_function(check_weather)
    agent.toolkit.register_tool_function(book_flight)

    # =========================================================
    # 4. 揭秘：大模型看到了什么？
    # =========================================================
    print("大模型收到的工具列表 (JSON Schemas):")
    schemas = agent.toolkit.get_json_schemas()
    
    # 打印工具名称，模拟 LLM 看到的视图
    tool_names = [tool['function']['name'] for tool in schemas]
    print(f"Total tools: {len(tool_names)}")
    print(f"Tools list: {tool_names}")
    
    # 我们可以看到，列表中既有 plan 工具，也有 weather 工具
    # ['create_plan', 'update_subtask_state', ..., 'check_weather', 'book_flight']

    print("\n---------------------------------------------------------")
    print("模拟执行流程 (Mental Walkthrough):")
    print("---------------------------------------------------------")
    print("1. 用户输入: '我要去北京出差，帮我查天气并订票'")
    print("2. Agent 思考 (Reasoning 1):")
    print("   - 输入: 用户请求 + 所有工具定义")
    print("   - 判断: 任务比较复杂，应该先规划。")
    print("   - 行动: 调用 `create_plan(subtasks=['查天气', '订票'])`")
    print("   (此时用到的是 Plan 工具)")
    
    print("\n3. PlanNotebook 工作:")
    print("   - 生成 Hint: <system-hint>当前计划: 1.查天气(todo) 2.订票(todo)。请开始第1步。</system-hint>")
    
    print("\n4. Agent 思考 (Reasoning 2):")
    print("   - 输入: 上一步结果 + System Hint ('请开始第1步')")
    print("   - 判断: 第1步是查天气。")
    print("   - 行动: 调用 `update_subtask_state(0, 'in_progress')` (可选) -> 调用 `check_weather('北京')`")
    print("   (此时用到的是 业务 工具)")

if __name__ == "__main__":
    main()
