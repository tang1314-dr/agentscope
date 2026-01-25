# -*- coding: utf-8 -*-
"""
AgentScope Platform Demo with Langfuse Integration
This script demonstrates how to build a comprehensive Agent Platform using:
1. AgentScope for Agent Runtime (Agents, Tools, Memory, RAG, Pipeline, A2A)
2. Langfuse for LLMOps (Tracing, Prompt Management, Evaluation)
"""

import os
import base64
import agentscope
from agentscope.agents import DialogAgent, UserAgent
from agentscope.pipeline import SequentialPipeline
from agentscope.message import Msg
from agentscope.rag import SimpleKnowledge, TextReader, MilvusLiteStore
from agentscope.embedding import OpenAIEmbedding
from agentscope.service import execute_python_code # Using the correct import path if available
# If agentscope.service is not available, we use agentscope.tool
try:
    from agentscope.service import execute_python_code
except ImportError:
    from agentscope.tool import execute_python_code

# We use the langfuse python SDK for Prompt Management and Scoring
from langfuse import Langfuse

# =============================================================================
# 1. Configuration & Initialization
# =============================================================================

# In a real platform, these would come from environment variables or a config service
LANGFUSE_PUBLIC_KEY = os.environ.get("LANGFUSE_PUBLIC_KEY", "pk-lf-mock")
LANGFUSE_SECRET_KEY = os.environ.get("LANGFUSE_SECRET_KEY", "sk-lf-mock")
LANGFUSE_HOST = os.environ.get("LANGFUSE_HOST", "https://cloud.langfuse.com")
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "sk-mock")

# Prepare OTLP Headers for Langfuse
auth_str = f"{LANGFUSE_PUBLIC_KEY}:{LANGFUSE_SECRET_KEY}"
auth_bytes = auth_str.encode("utf-8")
auth_b64 = base64.b64encode(auth_bytes).decode("ascii")

# Initialize AgentScope with Tracing enabled pointing to Langfuse
# This ensures ALL agent actions, tool calls, and RAG retrievals are traced
agentscope.init(
    project="AgentScope-Platform-Demo",
    name="full-module-demo",
    # Langfuse OTLP endpoint
    tracing_url=f"{LANGFUSE_HOST}/api/public/otel/v1/traces",
    model_configs=[
        {
            "config_name": "gpt-4",
            "model_type": "openai",
            "model_name": "gpt-4",
            "api_key": OPENAI_API_KEY,
        },
        {
            "config_name": "embedding-model",
            "model_type": "openai",
            "model_name": "text-embedding-3-small",
            "api_key": OPENAI_API_KEY,
        }
    ]
)

# Set env var for OTLP exporter (AgentScope uses OpenTelemetry under the hood)
os.environ["OTEL_EXPORTER_OTLP_HEADERS"] = f"Authorization=Basic {auth_b64}"

# Initialize Langfuse Client for Prompt Management & Scoring
langfuse = Langfuse(
    public_key=LANGFUSE_PUBLIC_KEY,
    secret_key=LANGFUSE_SECRET_KEY,
    host=LANGFUSE_HOST
)

# =============================================================================
# 2. RAG (Retrieval Augmented Generation) Setup
# =============================================================================

def setup_knowledge_base():
    """
    Sets up the RAG module.
    In a real platform, this would load from a vector DB service.
    """
    # 1. Initialize Embedding Model
    emb_model = OpenAIEmbedding(config_name="embedding-model")
    
    # 2. Initialize Store (MilvusLite is good for local/embedded)
    # Ensure you have `pymilvus` installed
    store = MilvusLiteStore(
        store_id="agent_platform_kb",
        dim=1536, # Dimension for text-embedding-3-small
        client_config={"uri": "./milvus_demo.db"}
    )
    
    # 3. Create Knowledge Base
    kb = SimpleKnowledge(embedding_store=store, embedding_model=emb_model)
    
    # 4. Ingest Data (if empty)
    # We use the text file created earlier
    reader = TextReader("./knowledge.txt")
    # This needs async execution in a real app, here we assume it's pre-loaded or run in async context
    # For demo purposes, we skip actual ingestion call if running synchronously without async loop
    # In a real app: await kb.add_documents(reader.read())
    
    return kb

# =============================================================================
# 3. Prompt Management (via Langfuse)
# =============================================================================

def get_agent_prompt(prompt_name, default_text):
    """
    Fetches a managed prompt from Langfuse.
    Falls back to default_text if connection fails or prompt missing.
    """
    try:
        # Fetch production version of the prompt
        prompt = langfuse.get_prompt(prompt_name)
        return prompt.compile() # Compile template to string
    except Exception as e:
        print(f"Warning: Could not fetch prompt '{prompt_name}' from Langfuse: {e}")
        return default_text

# =============================================================================
# 4. Agent Definitions
# =============================================================================

# System Prompts managed in Langfuse
CODER_SYS_PROMPT = get_agent_prompt(
    "coder-system-prompt", 
    "You are a helpful coding assistant. You can write python code."
)

REVIEWER_SYS_PROMPT = get_agent_prompt(
    "reviewer-system-prompt",
    "You are a code reviewer. Check the code for errors and style."
)

# Define Agents
user_agent = UserAgent(name="User")

coder_agent = DialogAgent(
    name="Coder",
    sys_prompt=CODER_SYS_PROMPT,
    model_config_name="gpt-4",
    # Enable memory (AgentScope agents have memory by default)
)

reviewer_agent = DialogAgent(
    name="Reviewer",
    sys_prompt=REVIEWER_SYS_PROMPT,
    model_config_name="gpt-4"
)

# =============================================================================
# 5. Tools & Services
# =============================================================================

# Wrap tool for agent usage
def run_code_tool(code: str):
    """Executes python code."""
    return execute_python_code(code)

# In AgentScope, tools are often passed to the model or used inside the agent's step.
# For this demo, we assume the Coder agent generates code and we might run it manually or via a ToolAgent.
# AgentScope's ReAct agent would natively use tools.

# =============================================================================
# 6. Pipeline (Workflow)
# =============================================================================

# Create a sequential pipeline: User -> Coder -> Reviewer
pipeline = SequentialPipeline([coder_agent, reviewer_agent])

# =============================================================================
# 7. Main Execution Flow
# =============================================================================

def main():
    print(">>> Starting Agent Platform Demo...")
    
    # 1. User Input
    user_msg = Msg(name="User", content="Write a Python function to calculate Fibonacci sequence", role="user")
    
    # 2. Run Pipeline
    # The pipeline execution is automatically traced by AgentScope -> OpenTelemetry -> Langfuse
    last_msg = pipeline(user_msg)
    
    print(f">>> Final Response: {last_msg.content}")
    
    # 3. Evaluation & Scoring (Post-Run)
    # We can add a score to the trace in Langfuse to indicate quality
    # In a real platform, this might come from user feedback (thumbs up/down) or automated eval
    
    # Since AgentScope handles the trace ID internally, we might need to extract it 
    # or just log a separate score if we don't have the trace ID handy in this context.
    # However, Langfuse SDK allows scoring by trace_id. 
    # AgentScope currently manages the trace context.
    
    # Example: Log a score for the overall execution
    # Note: In a real async environment, you'd capture the trace_id from the context.
    print(">>> Demo Completed. Check Langfuse Dashboard for the Trace.")

if __name__ == "__main__":
    main()
