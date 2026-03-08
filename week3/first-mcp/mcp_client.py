import asyncio
import json
from pathlib import Path

from fastmcp import Client


def load_server_script_from_mcp_json(
    server_name: str = "my-first-server",
) -> Path:
    repo_root = Path(__file__).resolve().parents[3]
    mcp_json_path = repo_root / ".vscode" / "mcp.json"

    if not mcp_json_path.exists():
        raise FileNotFoundError(f"未找到配置文件: {mcp_json_path}")

    with mcp_json_path.open("r", encoding="utf-8") as f:
        config = json.load(f)

    server_cfg = config.get("servers", {}).get(server_name)
    if not server_cfg:
        raise ValueError(f"mcp.json 中未找到 server: {server_name}")

    if server_cfg.get("type") != "stdio":
        raise ValueError(f"{server_name} 不是 stdio 类型")

    command = server_cfg.get("command")
    args = server_cfg.get("args", [])

    # 当前配置是: command=python, args=[.../my_server.py]
    if command != "python" or not args:
        raise ValueError(
            f"当前示例仅支持 command=python 且 args[0] 为 server 脚本，实际: command={command}, args={args}"
        )

    server_script = Path(args[0]).resolve()
    if not server_script.exists():
        raise FileNotFoundError(f"server 脚本不存在: {server_script}")

    return server_script


async def main() -> None:
    server_script = load_server_script_from_mcp_json("my-first-server")
    client = Client(server_script)

    async with client:
        tools = await client.list_tools()
        print("Available tools:")
        for t in tools:
            print(f"  - {t.name}: {t.description}")

        result = await client.call_tool("get_weather", {"city": "Tokyo"})
        print("Weather result:", result.data)


if __name__ == "__main__":
    asyncio.run(main())