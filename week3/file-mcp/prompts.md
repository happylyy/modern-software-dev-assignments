根据以下要求将coding_agent_from_scratch_lecture.py的功能，改写为使用mcp-client实现。
# 主流程：
1. read_file/list_files/edit_file 三个通过fileMcpServer调用
2. get_full_system_prompt() 会把每个工具的 docstring 拼进 SYSTEM_PROMPT，告诉模型如何按 tool: NAME({...}) 格式发起调用。
3. run_coding_agent_loop() 初始化 conversation=[system]，进入 REPL：读取用户输入并追加到对话。
# 工具调用循环：
1. 每轮用户输入后，进入内层 while True：调用 execute_llm_call_ollama()（mistral-nemo:12b）拿到模型回复。
2. extract_tool_invocations() 逐行解析 tool: 指令，提取 (tool_name, json_args) 列表。
3. 若无工具调用：直接输出助手文本并把该文本记入 conversation，本轮结束。
4. 若有工具调用：按名称执行本地 Python 函数，得到结果后以 tool_result({...}) 作为一条 user 消息回填给模型，继续内层循环，直到模型给出最终自然语言答复。
# 其他功能：
1. 识别未注册工具，增加异常处理

# Coding Agent 工作流时序图

```mermaid
sequenceDiagram
    autonumber
    participant U as User
    participant A as Agent Loop
    participant L as LLM (Ollama)
    participant P as Tool Parser
    participant T as Local Tools

    A->>A: 构建 system prompt（含工具说明）
    A->>U: 等待输入
    U->>A: 用户请求
    A->>L: 发送 conversation
    L-->>A: assistant_response
    A->>P: extract_tool_invocations(response)

    alt 无工具调用
        A->>U: 输出最终答复
        A->>A: assistant 消息写回 conversation
    else 存在工具调用
        loop 对每个 tool invocation
            A->>T: 执行 read_file/list_files/edit_file
            T-->>A: tool_result(JSON)
            A->>A: 以 user: tool_result(...) 回填 conversation
        end
        A->>L: 携带 tool_result 再次推理
        L-->>A: 下一轮回复（可能继续调工具）
    end

    A->>U: 本轮结束，继续下一次输入
```

## 说明

- 外层循环负责“持续会话交互”（读取用户输入）。
- 内层循环负责“直到拿到非工具回复”的推理-执行闭环。
- 工具调用协议为单行：`tool: TOOL_NAME({"k":"v"})`。
- 工具结果统一包装成 `tool_result(...)` 作为用户消息回喂模型。

