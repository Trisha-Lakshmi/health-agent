import httpx
import os
import asyncio
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
HEADERS = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

app = Server("github-mcp")

@app.list_tools()
async def list_tools():
    return [
        types.Tool(
            name="get_repo_health",
            description="Fetches health data from a GitHub repository",
            inputSchema={
                "type": "object",
                "properties": {
                    "owner": {"type": "string"},
                    "repo": {"type": "string"}
                },
                "required": ["owner", "repo"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "get_repo_health":
        owner = arguments["owner"]
        repo = arguments["repo"]
        base = f"https://api.github.com/repos/{owner}/{repo}"

        async with httpx.AsyncClient(headers=HEADERS, timeout=10) as client:
            repo_data = (await client.get(base)).json()
            issues = (await client.get(f"{base}/issues?state=open&per_page=100")).json()
            prs = (await client.get(f"{base}/pulls?state=open&per_page=100")).json()
            commits = (await client.get(f"{base}/commits?per_page=5")).json()
            contributors = (await client.get(f"{base}/contributors?per_page=100")).json()

        return [types.TextContent(
            type="text",
            text=str({
                "name": repo_data.get("full_name"),
                "stars": repo_data.get("stargazers_count"),
                "forks": repo_data.get("forks_count"),
                "open_issues_count": repo_data.get("open_issues_count"),
                "open_prs": len(prs) if isinstance(prs, list) else 0,
                "contributors": len(contributors) if isinstance(contributors, list) else 0,
                "last_commit": commits[0]["commit"]["author"]["date"] if isinstance(commits, list) and commits else "N/A",
                "language": repo_data.get("language"),
                "description": repo_data.get("description"),
                "created_at": repo_data.get("created_at"),
                "updated_at": repo_data.get("updated_at")
            })
        )]

async def main():
    async with stdio_server() as streams:
        await app.run(
            streams[0],
            streams[1],
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())
