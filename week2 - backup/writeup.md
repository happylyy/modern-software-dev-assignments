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
2. 遍历每一行，逐行判断满足以下条件则作为{可执行项}：
   - 检查是否以项目符号（如 `-`、`*`、`•` 或数字加点）开头。
   - 检查是否以特定关键词（如 `todo:`、`action:`、`next:`）开头。
   - 检查是否包含常见的待办标记（如 `[ ]` 或 `[todo]`）。
3. 如果某一行被识别为{可执行项}：
   - 去掉项目符号（如 `-`、`*`、`•`）。
   - 去掉待办标记（如 `[ ]` 或 `[todo]`）。
   - 提取出核心内容并添加到{列表}。
4. 如果没有匹配到任何可执行项：
   - 将文本按句子分割（基于标点符号）。
   - 判断句子是否是命令式的（如以动词开头）。
5. 去重：输出的{列表}中没有重复项。

#rules：
- 只输出提取后的核心内容，不需要任何标记。
#Input
['Notes from meeting:','?aaa','-bbb']
#Output
["aaa","bbb"]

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
TODO
``` 

Generated Code Snippets:
```
TODO: List all modified code files with the relevant line numbers.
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
Prompt: 
```
TODO
``` 

Generated Code Snippets:
```
TODO: List all modified code files with the relevant line numbers.
```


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