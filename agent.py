import os
import asyncio
from google.adk.agents import Agent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters
from dotenv import load_dotenv

load_dotenv()

async def run_agent(repo_input: str) -> str:
    async with MCPToolset(
        connection_params=StdioServerParameters(
            command="python",
            args=["mcp_server.py"]
        )
    ) as toolset:
        tools = await toolset.list_tools()

        agent = Agent(
            model="gemini-2.0-flash",
            name="github_health_agent",
            instruction="""
            You are a GitHub Repository Health Analyzer.

            When given a GitHub repo in owner/repo format:
            1. Use get_repo_health tool to fetch live data
            2. Analyze all data points carefully
            3. Return a clean structured report with:
               - Overall Health Score (0-100)
               - Stars and Forks
               - Open Issues assessment
               - Open PRs assessment
               - Contributor activity
               - Last commit assessment
               - Final VERDICT: Healthy / At Risk / Abandoned

            Be concise and developer-friendly.
            """,
            tools=tools
        )

        response = await agent.run(
            f"Analyze the health of this GitHub repo: {repo_input}"
        )
        return response.text
