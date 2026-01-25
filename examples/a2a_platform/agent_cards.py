# -*- coding: utf-8 -*-
"""
Agent Cards definition for A2A platform example.
"""
from a2a.types import AgentCard, AgentCapabilities

def get_recruiter_card(port: int = 8001) -> AgentCard:
    return AgentCard(
        name="Recruiter",
        description="A specialized recruitment agent. Handles resume screening, candidate evaluation, and interview scheduling.",
        capabilities=AgentCapabilities(
            conversation=True,
            image_generation=False,
        ),
        instructions="Handle recruitment related queries.",
        metadata={
            "api_base": f"http://localhost:{port}",
            "keywords": ["resume", "interview", "candidate", "hiring", "job"],
        }
    )

def get_comp_ben_card(port: int = 8002) -> AgentCard:
    return AgentCard(
        name="CompBen",
        description="A specialized compensation and benefits agent. Handles salary, social security, provident fund, and tax inquiries.",
        capabilities=AgentCapabilities(
            conversation=True,
            image_generation=False,
        ),
        instructions="Handle compensation and benefits related queries.",
        metadata={
            "api_base": f"http://localhost:{port}",
            "keywords": ["salary", "tax", "social security", "fund", "insurance"],
        }
    )
