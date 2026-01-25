# -*- coding: utf-8 -*-
"""
Agent Management Platform (CRUD + Versioning)
This module defines the data models and storage logic for managing agents.
"""
import os
import json
import time
from typing import List, Optional, Dict
from pydantic import BaseModel, Field
import uuid

# =============================================================================
# 1. Data Models (Pydantic)
# 定义 Agent 的配置结构
# =============================================================================

class AgentVersion(BaseModel):
    """Represents a specific version of an agent configuration."""
    version_id: str = Field(default_factory=lambda: uuid.uuid4().hex[:8])
    created_at: float = Field(default_factory=time.time)
    sys_prompt: str
    model_config_name: str  # Reference to a model config (e.g. "qwen-max")
    description: str
    tools: List[str] = [] # List of tool names enabled for this version

class AgentMetadata(BaseModel):
    """Represents the agent entity (container for versions)."""
    agent_id: str = Field(default_factory=lambda: uuid.uuid4().hex)
    name: str
    description: str
    active_version_id: Optional[str] = None
    versions: Dict[str, AgentVersion] = {}  # version_id -> Version
    
    def get_active_version(self) -> Optional[AgentVersion]:
        if self.active_version_id and self.active_version_id in self.versions:
            return self.versions[self.active_version_id]
        return None

# =============================================================================
# 2. Storage Manager
# 负责持久化存储 (这里使用简单的 JSON 文件)
# =============================================================================

class AgentRegistry:
    def __init__(self, storage_file: str = "agent_registry.json"):
        self.storage_file = storage_file
        self.agents: Dict[str, AgentMetadata] = {}
        self._load()

    def _load(self):
        if os.path.exists(self.storage_file):
            try:
                with open(self.storage_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for agent_id, agent_data in data.items():
                        self.agents[agent_id] = AgentMetadata(**agent_data)
            except Exception as e:
                print(f"Error loading registry: {e}")

    def _save(self):
        data = {aid: agent.model_dump() for aid, agent in self.agents.items()}
        with open(self.storage_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    # --- CRUD Operations ---

    def create_agent(self, name: str, description: str) -> AgentMetadata:
        """Create a new agent container."""
        agent = AgentMetadata(name=name, description=description)
        self.agents[agent.agent_id] = agent
        self._save()
        return agent

    def get_agent(self, agent_id: str) -> Optional[AgentMetadata]:
        return self.agents.get(agent_id)
        
    def get_agent_by_name(self, name: str) -> Optional[AgentMetadata]:
        for agent in self.agents.values():
            if agent.name == name:
                return agent
        return None

    def create_version(self, agent_id: str, sys_prompt: str, model_config: str, tools: List[str] = [], description: str = "Initial version") -> AgentVersion:
        """Add a new version to an existing agent."""
        agent = self.get_agent(agent_id)
        if not agent:
            raise ValueError(f"Agent {agent_id} not found")
            
        version = AgentVersion(
            sys_prompt=sys_prompt,
            model_config_name=model_config,
            tools=tools,
            description=description
        )
        
        agent.versions[version.version_id] = version
        # Auto-activate if it's the first version
        if not agent.active_version_id:
            agent.active_version_id = version.version_id
            
        self._save()
        return version

    def set_active_version(self, agent_id: str, version_id: str):
        agent = self.get_agent(agent_id)
        if not agent:
            raise ValueError(f"Agent {agent_id} not found")
        if version_id not in agent.versions:
            raise ValueError(f"Version {version_id} not found")
            
        agent.active_version_id = version_id
        self._save()
        
    def delete_agent(self, agent_id: str):
        if agent_id in self.agents:
            del self.agents[agent_id]
            self._save()

    def list_agents(self) -> List[AgentMetadata]:
        return list(self.agents.values())
