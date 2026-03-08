# Week 4 Write-up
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
### Automation #1
a. Design inspiration (e.g. cite the best-practices and/or sub-agents docs)
> 我参考了作业里“将重复流程做成可复用自动化”的思路，并把它迁移到 VS Code + Copilot 场景：
> - 用 Prompt 固化“先测试、后实现、最后验证”的行为约束；
> - 用 VS Code Tasks 固化可重复执行的质量门禁；
> - 两者组合后，把一次功能开发从“临时对话”变成“可复现流程”。

b. Design of each automation, including goals, inputs/outputs, steps
> **Automation 名称：Copilot TDD Flow（Prompt + Tasks）**
>
> **目标**
> - 让功能开发遵循 TDD：先写失败测试，再最小实现，通过后再做全量验证。
> - 降低漏跑测试、漏跑 lint、改动范围失控的风险。
>
> **输入**
> - Copilot Prompt 参数：具体功能需求（例如“实现 PUT /notes/{id} 并补测试”）。
> - Task 输入：目标测试文件路径（默认 `backend/tests/test_notes.py`）。
>
> **输出**
> - 代码改动（测试 + 实现）；
> - 质量检查结果（目标测试、全量测试、ruff）；
> - 失败时的修复建议和回滚建议。
>
> **步骤**
> 1. 在 Copilot Chat 使用 `.github/prompts/tdd-feature.prompt.md`，传入功能需求；
> 2. Copilot 先修改/新增测试，再做最小实现；
> 3. 在 VS Code 运行任务 `qa:tdd-flow`（顺序执行 `test:target` → `test:all` → `lint:ruff`）；
> 4. 根据任务结果迭代，直到通过。

c. How to run it (exact commands), expected outputs, and rollback/safety notes
> **How to run（VS Code）**
> 1. 打开 Copilot Chat，调用 Prompt：`.github/prompts/tdd-feature.prompt.md`，并传入需求文本；
> 2. 运行 `Tasks: Run Task`，选择 `qa:tdd-flow`；
> 3. 按提示输入目标测试文件（例如 `backend/tests/test_notes.py`）。
>
> **How to run（等价命令）**
> - `python -m pytest -q <目标测试文件>`
> - `python -m pytest -q backend/tests`
> - `python -m ruff check .`
>
> **Expected outputs**
> - 目标测试先失败后通过（体现 TDD）；
> - 全量测试通过（例如本仓库当前为 `3 passed`）；
> - `ruff check .` 输出 `All checks passed!`。
>
> **Rollback / safety notes**
> - 只允许最小范围改动（优先 `backend/tests` 与对应实现文件）；
> - 每次只做一个功能点，避免批量改动导致排错困难；
> - 若改坏，可用 `git restore <file>` 回滚单文件；
> - 未通过 `qa:tdd-flow` 不进入下一功能点。

d. Before vs. after (i.e. manual workflow vs. automated workflow)
> **Before（手工）**
> - 开发顺序不固定，容易先改代码后补测试；
> - 经常漏跑全量测试或 lint；
> - 失败排查依赖个人习惯，复现成本高。
>
> **After（自动化）**
> - Prompt 强制流程为“先测后改”；
> - Tasks 固定质量门禁为“目标测试→全量测试→ruff”；
> - 输出结构统一（改动文件、验证结果、风险/回滚），团队协作可读性更高。

e. How you used the automation to enhance the starter application
> TODO


### Automation #2
a. Design inspiration (e.g. cite the best-practices and/or sub-agents docs)
> TODO

b. Design of each automation, including goals, inputs/outputs, steps
> TODO

c. How to run it (exact commands), expected outputs, and rollback/safety notes
> TODO

d. Before vs. after (i.e. manual workflow vs. automated workflow)
> TODO

e. How you used the automation to enhance the starter application
> TODO


### *(Optional) Automation #3*
*If you choose to build additional automations, feel free to detail them here!*

a. Design inspiration (e.g. cite the best-practices and/or sub-agents docs)
> TODO

b. Design of each automation, including goals, inputs/outputs, steps
> TODO

c. How to run it (exact commands), expected outputs, and rollback/safety notes
> TODO

d. Before vs. after (i.e. manual workflow vs. automated workflow)
> TODO

e. How you used the automation to enhance the starter application
> TODO
