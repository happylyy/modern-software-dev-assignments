import asyncio
import inspect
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

MCP_TOOL_NAME_MAP = {
    "read_file": "read_file_tool",
    "list_files": "list_files_tool",
    "edit_file": "edit_file_tool",
}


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


def get_tool_str_representation(tool_name: str, tool_callable: Any) -> str:
    description = (tool_callable.__doc__ or "").strip() or "No description"
    return (
        "TOOL\n===\n"
        f"Name: {tool_name}\n"
        f"Description: {description}\n"
        f"Signature: {inspect.signature(tool_callable)}\n"
        "===============\n"
    )


def get_full_system_prompt(tool_registry: Dict[str, Any]) -> str:
    tool_str_repr = ""
    for tool_name, tool_callable in tool_registry.items():
        tool_str_repr += get_tool_str_representation(tool_name, tool_callable)
    return SYSTEM_PROMPT.format(tool_list_repr=tool_str_repr)


def extract_tool_invocations(text: str) -> List[Tuple[str, Dict[str, Any]]]:
    """
    Return list of (tool_name, args) requested in 'tool: name({...})' lines.
    The parser expects single-line, compact JSON in parentheses.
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


async def run_coding_agent_loop(server_name: str = "fileMcpServer") -> None:
    server_script = load_server_script_from_mcp_json(server_name)
    client = Client(server_script)

    async with client:
        tools = await client.list_tools()
        server_tool_names = {tool.name for tool in tools}

        async def read_file(filename: str) -> Any:
            """
            Gets the full content of a file provided by the user.
            :param filename: The name of the file to read.
            :return: The file content and metadata from MCP server.
            """
            return await client.call_tool(
                MCP_TOOL_NAME_MAP["read_file"],
                {"filename": filename},
            )

        async def list_files(path: str) -> Any:
            """
            Lists the files in a directory provided by the user.
            :param path: The path to the directory to list files from.
            :return: A list of files and metadata from MCP server.
            """
            return await client.call_tool(
                MCP_TOOL_NAME_MAP["list_files"],
                {"path": path},
            )

        async def edit_file(path: str, old_str: str, new_str: str) -> Any:
            """
            Replaces first occurrence of old_str with new_str in file. If old_str is empty,
            creates/overwrites file with new_str.
            :param path: The path to the file to edit.
            :param old_str: The string to replace.
            :param new_str: The replacement string.
            :return: Edit operation result from MCP server.
            """
            return await client.call_tool(
                MCP_TOOL_NAME_MAP["edit_file"],
                {"path": path, "old_str": old_str, "new_str": new_str},
            )

        tool_registry = {
            "read_file": read_file,
            "list_files": list_files,
            "edit_file": edit_file,
        }

        missing_tools = [
            logical_name
            for logical_name, mcp_name in MCP_TOOL_NAME_MAP.items()
            if mcp_name not in server_tool_names
        ]
        if missing_tools:
            raise RuntimeError(
                f"MCP server missing required tools: {missing_tools}; "
                f"available: {sorted(server_tool_names)}"
            )

        system_prompt = get_full_system_prompt(tool_registry)
        print(system_prompt)

        conversation: List[Dict[str, str]] = [
            {
                "role": "system",
                "content": system_prompt,
            }
        ]

        while True:
            try:
                user_input = input(f"{YOU_COLOR}You:{RESET_COLOR}:")
            except (KeyboardInterrupt, EOFError):
                break

            user_input = user_input.strip()
            if user_input.lower() in {"quit", "exit"}:
                break

            conversation.append(
                {
                    "role": "user",
                    "content": user_input,
                }
            )

            while True:
                try:
                    assistant_response = execute_llm_call_ollama(conversation)
                except Exception as exc:
                    error_text = f"LLM调用失败: {exc}"
                    print(f"{ASSISTANT_COLOR}Assistant:{RESET_COLOR}: {error_text}")
                    conversation.append(
                        {
                            "role": "assistant",
                            "content": error_text,
                        }
                    )
                    break
                print("Raw assistant response:", assistant_response)
                tool_invocations = extract_tool_invocations(assistant_response)
                print("Tool invocations:", tool_invocations)

                if not tool_invocations:
                    print(f"{ASSISTANT_COLOR}Assistant:{RESET_COLOR}: {assistant_response}")
                    conversation.append(
                        {
                            "role": "assistant",
                            "content": assistant_response,
                        }
                    )
                    break

                conversation.append(
                    {
                        "role": "assistant",
                        "content": assistant_response,
                    }
                )

                for tool_name, args in tool_invocations:
                    if tool_name not in tool_registry:
                        tool_result: Any = {
                            "error": f"unknown tool: {tool_name}",
                            "available_tools": list(tool_registry.keys()),
                        }
                    else:
                        try:
                            print(tool_name, args)
                            if tool_name == "read_file":
                                result = await tool_registry[tool_name](
                                    args.get("filename", ".")
                                )
                            elif tool_name == "list_files":
                                result = await tool_registry[tool_name](
                                    args.get("path", ".")
                                )
                            elif tool_name == "edit_file":
                                result = await tool_registry[tool_name](
                                    args.get("path", "."),
                                    args.get("old_str", ""),
                                    args.get("new_str", ""),
                                )
                            else:
                                result = {
                                    "error": f"tool dispatch not implemented: {tool_name}"
                                }
                            tool_result = result.data if hasattr(result, "data") else result
                        except Exception as exc:
                            tool_result = {"error": str(exc)}

                    conversation.append(
                        {
                            "role": "user",
                            "content": f"tool_result({json.dumps(tool_result, ensure_ascii=False)})",
                        }
                    )


if __name__ == "__main__":
    asyncio.run(run_coding_agent_loop())
