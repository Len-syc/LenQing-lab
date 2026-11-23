`Load Only When Needed`
- Inject specialized knowledge only when the task actually needs it.

The system prompt contains the skill catalog; `load_skill` returns the full`SKILL.md`

**Harness Layer**: Knowledge loading — show the model which skills exist, then load one by name.

## 问题

假设某个项目有一套 React 组件规范、一份 SQL 风格指南和一份 API 设计文档。我们希望 Agent 在开发过程中遵守这些规范，最直接的做法就是把它们全部放进 system prompt：

```python
SYSTEM = (
    f"You are a coding agent. "
    + open("docs/react-style.md").read()
    + open("docs/sql-style.md").read()
    + open("docs/api-design.md").read()
)
```

这种做法能让 Agent 读到所有规范，但问题在于，三份文档被固定放进了 system prompt，无法根据当前任务只选择需要的那一份。每次调用 LLM 时，三份文档的全文都会一起发送给模型。当前任务只修改 React 组件时，实际需要的只有 React 组件规范；SQL 风格指南和 API 设计文档与任务无关，却仍然占用输入 token 和上下文窗口，留给代码、对话和工具结果的空间也会变少。

## 解决方案

![Pasted image 20261105100242](image/Pasted%20image%2020261105100242.png)

启动时，`SkillLoader` 扫描 `skills/*/SKILL.md`，读取 YAML frontmatter 中的 `name` 和 `description`，并把这份目录加入 system prompt。模型需要完整说明时，调用 `load_skill(name)`；返回的 `SKILL.md` 作为 `tool_result` 追加到消息列表。

| 内容            | 进入模型的位置       | 何时加入              |
| ------------- | ------------- | ----------------- |
| 技能名称和描述       | system prompt | 启动时               |
| 完整 `SKILL.md` | `tool_result` | 调用 `load_skill` 时 |
