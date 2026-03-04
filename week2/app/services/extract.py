from __future__ import annotations

import os
import re
from typing import List
import json
from typing import Any
from ollama import chat
from dotenv import load_dotenv

load_dotenv()

BULLET_PREFIX_PATTERN = re.compile(r"^\s*([-*•]|\d+\.)\s+")
KEYWORD_PREFIXES = (
    "todo:",
    "action:",
    "next:",
)


def _is_action_line(line: str) -> bool:
    stripped = line.strip().lower()
    if not stripped:
        return False
    if BULLET_PREFIX_PATTERN.match(stripped):
        return True
    if any(stripped.startswith(prefix) for prefix in KEYWORD_PREFIXES):
        return True
    if "[ ]" in stripped or "[todo]" in stripped:
        return True
    return False


def extract_action_items(text: str) -> List[str]:
    print(f"Extracting action items from text: \n{text}")
    lines = text.splitlines()
    extracted: List[str] = []
    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            continue
        if _is_action_line(line):
            cleaned = BULLET_PREFIX_PATTERN.sub("", line)
            cleaned = cleaned.strip()
            # Trim common checkbox markers
            cleaned = cleaned.removeprefix("[ ]").strip()
            cleaned = cleaned.removeprefix("[todo]").strip()
            extracted.append(cleaned)
    # Fallback: if nothing matched, heuristically split into sentences and pick imperative-like ones
    if not extracted:
        sentences = re.split(r"(?<=[.!?])\s+", text.strip())
        for sentence in sentences:
            s = sentence.strip()
            if not s:
                continue
            if _looks_imperative(s):
                extracted.append(s)
    # Deduplicate while preserving order
    seen: set[str] = set()
    unique: List[str] = []
    for item in extracted:
        lowered = item.lower()
        if lowered in seen:
            continue
        seen.add(lowered)
        unique.append(item)
    print(unique)
    return unique


SYSTEM_PROMPT_1 = """你是一个智能助手，专注于从文本中提取可执行项。请按照以下规则处理输入文本，并返回一个 JSON 数组，包含所有提取到的可执行项：
规则：
1. 将输入文本按行分割为多个字符串。
2. {可执行项}的提取规则
   - 检查是否以项目符号（如 `-`、`*`、`•` 或数字加点）开头。
   - 检查是否以特定关键词（如 `todo:`、`action:`、`next:`）开头。
   - 检查是否包含常见的待办标记（如 `[ ]` 或 `[todo]`）。
3. 遍历每一行提取{可执行项}，如果某一行没有匹配到则跳过
4. 如果某一行被识别为{可执行项}：
   - 去掉项目符号（如 `-`、`*`、`•`）。
   - 去掉待办标记（如 `[ ]` 或 `[todo]`）。
   - 提取出核心内容并添加到结果列表。
5. 如果没有匹配到任何可执行项：
   - 将文本按句子分割（基于标点符号）。
   - 判断句子是否是命令式的（如以动词开头）。

#rules：
- 只输出提取后的核心内容，不需要任何标记。
示例：
Input:"Notes from meeting:','?aaa','-bbb'"
Output:["aaa","bbb"]
Input: ['- [ ] Task A','[todo] Task A','- [ ] Task B']
Output: ['Task A', 'Task B']
"""

SYSTEM_PROMPT_2 = """将输入的list去重并保持原有顺序，输出一个新的list"""

def extract_action_items_llm(text: str) -> List[str]:
    lines = text.splitlines()
    print(f"Extracting action items from text with LLM: \n{lines}")
    response = chat(
        model="llama3.1:8b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT_1},
            {"role": "user", "content": f"{lines}"}
        ],
        format="json",  # 强制 JSON 输出（Ollama 支持）
        options={"temperature": 0.1}  # 低温度，稳定输出
    )
    # 解析 JSON 响应
    content = response.message.content.strip()

    print(f"LLM first output: {content}")

    response = chat(
        model="llama3.1:8b",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT_1},
            {"role": "user", "content": f"{content}"}
        ],
        format="json",  # 强制 JSON 输出（Ollama 支持）
        options={"temperature": 0.1}  # 低温度，稳定输出
    )
    # 解析 JSON 响应
    content = response.message.content.strip()

    print(f"LLM second output: {content}")

    try:
        parsed_content = json.loads(content)
        if isinstance(parsed_content, dict) and "items" in parsed_content:
            return parsed_content["items"]
        else:
            print("Unexpected JSON structure, returning raw content.")
            return [line.strip("- *•") for line in content.splitlines() if line.strip()]
    except json.JSONDecodeError:
        # JSON 解析失败，尝试按行分割
        print(f"Failed to parse JSON response: {content}")
        return [line.strip("- *•") for line in content.splitlines() if line.strip()]
    except Exception as e:
        # LLM 调用失败，返回空列表触发回退
        print(f"LLM extraction failed: {e}")
        return []


def _looks_imperative(sentence: str) -> bool:
    words = re.findall(r"[A-Za-z']+", sentence)
    if not words:
        return False
    first = words[0]
    # Crude heuristic: treat these as imperative starters
    imperative_starters = {
        "add",
        "create",
        "implement",
        "fix",
        "update",
        "write",
        "check",
        "verify",
        "refactor",
        "document",
        "design",
        "investigate",
    }
    return first.lower() in imperative_starters

