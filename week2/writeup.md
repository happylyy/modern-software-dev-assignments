# Week 2 Write-up
Tip: To preview this markdown file
- On Mac, press `Command (⌘) + Shift + V`
- On Windows/Linux, press `Ctrl + Shift + V`

## INSTRUCTIONS

Fill out all of the `TODO`s in this file.

## SUBMISSION DETAILS

Name: **TODO** \
SUNet ID: **TODO** \
Citations: **TODO**

This assignment took me about **TODO** hours to do. 


## YOUR RESPONSES
For each exercise, please include what prompts you used to generate the answer, in addition to the location of the generated response. Make sure to clearly add comments in your code documenting which parts are generated.

### Exercise 1: Scaffold a New Feature

#### Prompt: 
你是一个智能助手，专注于从文本中提取可执行项。请按照以下规则处理输入文本，并返回一个 JSON 数组，包含所有提取到的可执行项：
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
   - 提取出核心内容并添加到{列表}。
5. 如果没有匹配到任何可执行项：
   - 将文本按句子分割（基于标点符号）。
   - 判断句子是否是命令式的（如以动词开头）。
6. 去重：输出的{列表}中没有重复项。

#rules：
- 只输出提取后的核心内容，不需要任何标记。
示例：
Input:"Notes from meeting:','?aaa','-bbb'"
Output:["aaa","bbb"]
Input: "- [ ] Task A\n- [ ] Task A\n- [ ] Task B"
Output: ["Task A", "Task B"]

#### Inputs:
```
- [ ] 完成项目文档
* 修复登录bug  
1. 部署到生产环境
TODO: 联系客户
action: 更新API
完成项目文档  # 重复项（测试去重）
请记得明天提交报告。Fix the critical issue immediately.
```

#### Generated Code Snippets:
```
- 完成项目文档
- 修复登录bug
- 部署到生产环境
- 联系客户
- 更新API
```

### Exercise 2: Add Unit Tests
Prompt: 
```
为 extract_action_items_llm() 编写单元测试，涵盖 week2/tests/test_extract.py 中的多种输入（例如，项目符号列表、以关键字前缀的行、空输入）
``` 

Generated Code Snippets:
```
def test_extract_action_items_llm_bullets():
    text = """
    - [ ] Finish the report
    * Call the client
    1. Schedule a meeting
    """.strip()

    items = extract_action_items_llm(text)
    assert items == ["Finish the report", "Call the client", "Schedule a meeting"]


def test_extract_action_items_llm_keywords():
    text = """
    todo: Update the documentation
    action: Fix the login bug
    next: Deploy the application
    """.strip()

    items = extract_action_items_llm(text)
    assert items == ["Update the documentation", "Fix the login bug", "Deploy the application"]

```

### Exercise 3: Refactor Existing Code for Clarity
Prompt: 
```
TODO
``` 

Generated/Modified Code Snippets:
```
TODO: List all modified code files with the relevant line numbers. (We anticipate there may be multiple scattered changes here – just produce as comprehensive of a list as you can.)
```


### Exercise 4: Use Agentic Mode to Automate a Small Task
Prompt1: 
```
我想要更新前端页面，增加一个“Extract LLM”按钮，点击时通过新的端点触发extract_action_items_llm(text)过程。
请给出实现上述功能的提示词
``` 

Generated Code Snippets:
```
请在当前项目（week2）中实现“Extract LLM”功能，要求如下：

1) 后端 FastAPI
- 文件：week2/app/routers/action_items.py
- 新增一个端点：POST /action-items/extract-llm
- 逻辑与现有 /action-items/extract 基本一致，但必须调用 extract_action_items_llm(text)
- 支持 payload:
  - text: string（必填，空值返回 400）
  - save_note: boolean（可选，true 时保存 note）
- 返回结构与现有 /extract 保持一致：
  {
    "note_id": ...,
    "items": [{"id": ..., "text": ...}, ...]
  }

2) 前端页面
- 文件：week2/app/frontend/index.html
- 在现有“Extract”按钮旁新增“Extract LLM”按钮
- 点击“Extract LLM”时调用 POST /action-items/extract-llm
- 请求体与原 Extract 一致（包含 text 和 save_note）
- 成功后复用现有结果渲染逻辑（列表展示 action items）
- 增加加载状态与错误提示（例如按钮禁用、失败提示）

3) 兼容性与代码风格
- 不破坏原有“Extract”流程（原按钮继续调用 /action-items/extract）
- 尽量复用现有 API 调用函数与状态管理
- 代码风格与项目保持一致，必要处补充注释

4) 验收标准
- 输入文本后，点击“Extract”走规则抽取；点击“Extract LLM”走 LLM 抽取
- 两个按钮都能正确写入数据库并返回 item id
- 空文本时前后端都能给出明确错误信息

请直接给出需要修改的文件列表和具体代码改动。
```

Prompt2: 
提示词：使用prompt1的输出作为提示词继续提问
交互模式为Agent




### Exercise 5: Generate a README from the Codebase
Prompt: 
```
TODO
``` 

Generated Code Snippets:
```
TODO: List all modified code files with the relevant line numbers.
```


## SUBMISSION INSTRUCTIONS
1. Hit a `Command (⌘) + F` (or `Ctrl + F`) to find any remaining `TODO`s in this file. If no results are found, congratulations – you've completed all required fields. 
2. Make sure you have all changes pushed to your remote repository for grading.
3. Submit via Gradescope. 