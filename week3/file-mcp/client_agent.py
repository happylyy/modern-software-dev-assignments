import asyncio
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

from fastmcp import Client
from ollama import chat

SYSTEM_PROMPT = """
您是一名编码助理，其目标是帮助我们解决编码任务。
您可以使用一系列可以执行的工具。这些是您可以使用的工具：

{tool_list_repr}

当你想使用工具时，请按照以下格式只回复一行: 'tool: TOOL_NAME({{JSON_ARGS}})' 不用增加其他内容.
使用带有双引号的紧凑单行JSON。 在收到 tool_result(...) 信息后，继续任务。
如果不需要工具，则正常响应。
"""


YOU_COLOR = "\u001b[94m"
ASSISTANT_COLOR = "\u001b[93m"
RESET_COLOR = "\u001b[0m"


def load_server_script_from_mcp_json(server_name: str = "fileMcpServer") -> Path:
    repo_root = Path(__file__).resolve().parents[3]
    mcp_json_path = repo_root / ".vscode" / "mcp.json"

    if not mcp_json_path.exists():
        raise FileNotFoundError(f"未找到配置文件: {mcp_json_path}")

    with mcp_json_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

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
            "当前示例仅支持 command=python 且 args[0] 为 server 脚本，"
            f"实际: command={command}, args={args}"
        )

    server_script = Path(args[0]).resolve()
    if not server_script.exists():
        raise FileNotFoundError(f"server 脚本不存在: {server_script}")

    return server_script


def execute_llm_call_ollama(conversation: List[Dict[str, str]]) -> str:
    response = chat(
        model="mistral-nemo:12b",
        messages=conversation,
        options={"temperature": 0.1},
    )
    return response.message.content.strip()


def extract_tool_invocations(text: str) -> List[Tuple[str, Dict[str, Any]]]:
    """
    Parse lines in format: tool: TOOL_NAME({"arg":"value"})
    """
    invocations: List[Tuple[str, Dict[str, Any]]] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line.startswith("tool:"):
            continue
        try:
            after = line[len("tool:") :].strip()
            tool_name, rest = after.split("(", 1)
            tool_name = tool_name.strip()
            if not rest.endswith(")"):
                continue
            json_str = rest[:-1].strip()
            args = json.loads(json_str)
            if isinstance(args, dict):
                invocations.append((tool_name, args))
        except Exception:
            continue
    return invocations


class FileMCPAgent:
    def __init__(self, server_name: str = "fileMcpServer") -> None:
        server_script = load_server_script_from_mcp_json(server_name)
        self.client = Client(server_script)

    @staticmethod
    def _tool_signature(tool: Any) -> str:
        schema = getattr(tool, "inputSchema", None)
        if schema is None:
            schema = getattr(tool, "input_schema", None)
        if not isinstance(schema, dict):
            return f"{tool.name}(...)"

        properties = schema.get("properties", {})
        required = set(schema.get("required", []))
        if not isinstance(properties, dict) or not properties:
            return f"{tool.name}()"

        params = []
        for param_name, meta in properties.items():
            param_type = "Any"
            if isinstance(meta, dict):
                param_type = meta.get("type", "Any")
            if param_name in required:
                params.append(f"{param_name}: {param_type}")
            else:
                params.append(f"{param_name}: {param_type} = None")

        return f"{tool.name}({', '.join(params)})"

    def get_full_system_prompt(self, tools: List[Any]) -> str:
        tool_parts = []
        for tool in tools:
            description = getattr(tool, "description", "") or "No description"
            signature = self._tool_signature(tool)
            tool_parts.append(
                "TOOL\n"
                "===\n"
                f"Name: {tool.name}\n"
                f"Description: {description}\n"
                f"Signature: {signature}\n"
                "===============\n"
            )
        return SYSTEM_PROMPT.format(tool_list_repr="\n".join(tool_parts))

    async def run(self) -> None:
        async with self.client:
            tools = await self.client.list_tools()
            tool_names = {tool.name for tool in tools}

            system_prompt = self.get_full_system_prompt(tools)
            conversation: List[Dict[str, str]] = [{"role": "system", "content": system_prompt}]

            print("已连接 fileMcpServer，可用工具：")
            for tool in tools:
                print(f"  - {tool.name}")
            print("\n输入任务描述，输入 quit/exit 退出。")

            while True:
                user_input = input(f"\n{YOU_COLOR}You:{RESET_COLOR} ").strip()
                if not user_input:
                    continue
                if user_input.lower() in {"quit", "exit"}:
                    print("客户端已退出")
                    return

                conversation.append({"role": "user", "content": user_input})

                while True:
                    assistant_response = execute_llm_call_ollama(conversation)
                    tool_invocations = extract_tool_invocations(assistant_response)

                    if not tool_invocations:
                        print(f"{ASSISTANT_COLOR}Assistant:{RESET_COLOR} {assistant_response}")
                        conversation.append({"role": "assistant", "content": assistant_response})
                        break

                    conversation.append({"role": "assistant", "content": assistant_response})

                    for tool_name, args in tool_invocations:
                        if tool_name not in tool_names:
                            tool_result: Any = {"error": f"unknown tool: {tool_name}"}
                        else:
                            try:
                                print(f"调用工具: {tool_name}({json.dumps(args, ensure_ascii=False)})")
                                result = await self.client.call_tool(tool_name, args)
                                tool_result = result.data if hasattr(result, "data") else result
                            except Exception as exc:
                                tool_result = {"error": str(exc)}

                        tool_result_text = f"tool_result({json.dumps(tool_result, ensure_ascii=False)})"
                        conversation.append({"role": "user", "content": tool_result_text})
                        print(f"工具结果: {json.dumps(tool_result, ensure_ascii=False)}")


async def main() -> None:
    agent = FileMCPAgent(server_name="fileMcpServer")
    await agent.run()


if __name__ == "__main__":
    asyncio.run(main())
