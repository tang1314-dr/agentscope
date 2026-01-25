# -*- coding: utf-8 -*-
"""
Sub-Agent Server for A2A platform example.
Run this script to start a specialized agent server.

Usage:
    python sub_agent_server.py --role recruiter --port 8001
    python sub_agent_server.py --role compben --port 8002
"""
import argparse
import os
import uuid
from typing import AsyncGenerator, Any

import uvicorn
from a2a.server.events import Event
from a2a.types import (
    TaskStatus,
    TaskState,
    MessageSendParams,
    TaskStatusUpdateEvent,
)
from a2a.server.apps import A2AStarletteApplication

from agentscope.agent import ReActAgent
from agentscope.formatter import DashScopeChatFormatter, A2AChatFormatter
from agentscope.model import DashScopeChatModel
from agentscope.pipeline import stream_printing_messages
from agentscope.session import JSONSession
from agent_cards import get_recruiter_card, get_comp_ben_card

# Define specific prompts for different roles
ROLES = {
    "recruiter": {
        "name": "Recruiter",
        "sys_prompt": "你是招聘专家。你的职责是筛选简历和评估候选人。不要回答与招聘无关的问题。",
        "card_func": get_recruiter_card
    },
    "compben": {
        "name": "CompBen",
        "sys_prompt": "你是薪酬福利专家。负责解答社保、公积金和薪资政策问题。",
        "card_func": get_comp_ben_card
    }
}

class RoleBasedStreamHandler:
    def __init__(self, role_config: dict):
        self.role_config = role_config

    async def on_message_send_stream(
        self,
        params: MessageSendParams,
        *args: Any,
        **kwargs: Any,
    ) -> AsyncGenerator[Event, None]:
        task_id = params.message.task_id or uuid.uuid4().hex
        context_id = params.message.context_id or "default-context"

        # Initialize Agent
        # In a real scenario, you might want to reuse the agent instance or load from session
        agent = ReActAgent(
            name=self.role_config["name"],
            sys_prompt=self.role_config["sys_prompt"],
            model=DashScopeChatModel(
                model_name="qwen-max",
                api_key=os.getenv("DASHSCOPE_API_KEY"),
            ),
            formatter=DashScopeChatFormatter(),
            # Add specific tools here if needed
            # toolkit=... 
        )

        # Convert A2A message to AgentScope Msg
        formatter = A2AChatFormatter()
        as_msg = await formatter.format_a2a_message(
            name=self.role_config["name"],
            message=params.message,
        )

        # Signal working state
        yield TaskStatusUpdateEvent(
            task_id=task_id,
            context_id=context_id,
            status=TaskStatus(state=TaskState.working),
            final=False,
        )

        # Run Agent and Stream Response
        async for msg, last in stream_printing_messages(
            agents=[agent],
            coroutine_task=agent(as_msg),
        ):
            if last:
                a2a_message = await formatter.format([msg])
                yield TaskStatusUpdateEvent(
                    task_id=task_id,
                    context_id=context_id,
                    status=TaskStatus(
                        state=TaskState.working,
                        message=a2a_message,
                    ),
                    final=False,
                )

        # Finish task
        yield TaskStatusUpdateEvent(
            task_id=task_id,
            context_id=context_id,
            status=TaskStatus(state=TaskState.completed),
            final=True,
        )

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--role", type=str, required=True, choices=["recruiter", "compben"])
    parser.add_argument("--port", type=int, required=True)
    args = parser.parse_args()

    role_config = ROLES[args.role]
    agent_card = role_config["card_func"](args.port)
    
    print(f"Starting {args.role} agent on port {args.port}...")
    
    handler = RoleBasedStreamHandler(role_config)
    app_instance = A2AStarletteApplication(
        agent_card,
        handler,
    )
    app = app_instance.build()
    
    uvicorn.run(app, host="0.0.0.0", port=args.port)
