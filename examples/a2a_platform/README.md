<!--
 * @Author: tangwb liaoningtwb@163.com
 * @Date: 2026-01-25 14:23:59
 * @LastEditors: tangwb liaoningtwb@163.com
 * @LastEditTime: 2026-01-25 14:24:00
 * @FilePath: /agentscope/examples/a2a_platform/README.md
 * @Description: 这是默认设置,请设置`customMade`, 打开koroFileHeader查看配置 进行设置: https://github.com/OBKoro1/koro1FileHeader/wiki/%E9%85%8D%E7%BD%AE
-->
# A2A Platform Example

This example demonstrates how to build a **Multi-Agent Platform** using the Agent-to-Agent (A2A) protocol.
It consists of a central **Platform (Router)** and multiple distributed **Sub-Agents (Specialists)**.

## Architecture

1.  **Platform (Router)**: `platform_main.py`
    - Runs a `ReActAgent` as the main interface.
    - Connects to remote sub-agents using `A2AAgent`.
    - Routes user queries to the appropriate sub-agent.

2.  **Sub-Agents**: `sub_agent_server.py`
    - Runs specialized agents (Recruiter, CompBen) as HTTP servers.
    - Implements the A2A protocol for communication.

## Prerequisites

Install required packages:
```bash
pip install agentscope[a2a] a2a-sdk[http-server]
```

## How to Run

You need to run 3 separate terminal processes.

### 1. Start the Recruiter Agent (Terminal 1)
```bash
python sub_agent_server.py --role recruiter --port 8001
```

### 2. Start the CompBen Agent (Terminal 2)
```bash
python sub_agent_server.py --role compben --port 8002
```

### 3. Start the Platform (Terminal 3)
```bash
python platform_main.py
```

## Interaction

In the Platform terminal, try asking:
- "帮我筛选一下这份简历" (Should trigger Recruiter Agent)
- "我想了解公积金缴纳比例" (Should trigger CompBen Agent)
