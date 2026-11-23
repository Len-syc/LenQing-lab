`Break Large Tasks into Small Ones with Clean Context`
- Subagents give each subtask a clean message history while preserving the main thread.
Subagent 从全新的 `messages[]` 开始。最终文本返回父循环，中间对话不会进入父上下文。
**Harness 层**: 委派 — 在另一段对话上下文中处理一个明确的子任务。

## 问题

Agent 在修一个 bug。为了追踪调用链，它读取了许多文件；每次工具调用和结果都会留在父循环的 `messages[]` 中。调用链已经弄清以后，多数中间细节不再需要，却仍然占用上下文。


## 解决方案

![Pasted image 20261102201008](image/Pasted%20image%2020261102201008.png)
调用 `task` 时，会同步运行一个使用全新 `messages[]` 的嵌套 Agent Loop。循环结束后，它的最终文本会成为父对话中的工具结果。

这里隔离的是消息，不是进程或文件系统。父 Agent 与子 Agent 共享 `WORKDIR`，写文件和命令仍会影响同一个工作区。子 Agent 拥有五个基础工具，但没有 `task`；它的工具调用与父 Agent 使用同一组权限和生命周期 Hooks。

和前文在tool那篇讲过的一样，子代理属于工具
所以本质上就是一个工具，

**run_subagent** 创建新的消息列表，运行嵌套循环，并返回最终文本：

```python
SUB_TOOLS = list(BASE_TOOLS)  # no task tool

def run_subagent(prompt: str) -> str:
    messages = [{"role": "user", "content": prompt}]

    for _ in range(30):
        response = client.messages.create(
            model=MODEL, system=SUB_SYSTEM,
            messages=messages, tools=SUB_TOOLS, max_tokens=8000,
        )
        messages.append({"role": "assistant", "content": response.content})
        tool_calls = [
            block for block in response.content if block.type == "tool_use"
        ]
        if not tool_calls:
            return extract_text(response.content) or "(no summary)"

        results = []
        for block in tool_calls:
            output = execute_tool(block, SUB_HANDLERS)
            results.append({... "content": output})
        messages.append({"role": "user", "content": results})

    return "Subagent stopped after 30 turns without a final answer."
```

主 Agent 调用时，跟调其他工具一样：

```python
TASK_TOOL = {
    "name": "task",
    "description": "Run a subagent with fresh conversation context and return its final text.",
    "input_schema": {
        "type": "object",
        "properties": {"prompt": {"type": "string"}},
        "required": ["prompt"],
    },
}

TOOLS = [*BASE_TOOLS, TASK_TOOL]
TOOL_HANDLERS = {**BASE_HANDLERS, "task": run_subagent}
```
也因此，子代理可以复用，另一个任务创建的子代理，如果在其他任务适用，也可以调用，就像工具一样
但要记住，虽然是工具，但属于task_tool，不是base_tool，然后他们调用的基础工具是一样的，但HANDLER不一样，分为：`TOOL_HANDLERS` 和 `SUB_HANDLERS`，
``` python
TOOLS = [*BASE_TOOLS, TASK_TOOL]
TOOL_HANDLERS = {**BASE_HANDLERS, "task": run_subagent}
```
tools也分为了2种，一个是base_tool,一个是task_tool


实际边界如下：

| 决策   | 选择                     | 原因                       |
| ---- | ---------------------- | ------------------------ |
| 对话   | 全新的 `messages[]`       | 不把父对话复制给子 Agent          |
| 执行   | 同一进程和 `WORKDIR`        | 两个循环都能看到文件系统修改           |
| 返回值  | 只返回最终文本                | 子 Agent 的工具调用和结果不进入父消息列表 |
| 委派深度 | `SUB_TOOLS` 中没有 `task` | 本章只允许一层委派                |
| 工具策略 | 共享 Hooks               | 父子循环使用相同的权限检查            |
父 Agent 与其他工具一样，通过 handler map 分发 `task`。子 Agent 使用 `SUB_SYSTEM`、`SUB_TOOLS` 和自己的局部 `messages` 列表。



## 流程图
![Pasted image 20261102202117](image/Pasted%20image%2020261102202117.png)

![Pasted image 20261102202153](image/Pasted%20image%2020261102202153.png)

`execute_tool()`
	出现了这个函数，其实这个在loop主循环里就有，但这次把它单独写成函数，是为了方便复用，子代理和agent_loop一样，是共用同一套工具的，也因此需要`execute_tool()`为了防止重复造轮子，把它从agent_loop里抽出来

``` python
def run_subagent(prompt: str) -> str:          # code.py:276
    messages = [{"role": "user", "content": prompt}]
    for _ in range(30):
        response = client.messages.create(
            model=MODEL, system=SUB_SYSTEM,
            messages=messages,
            tools=SUB_TOOLS,                    # 子代理自己的工具表
            ...
        )
        ...
        for block in tool_calls:
            output = execute_tool(block, SUB_HANDLERS)   # ← code.py:303 在这里！
            results.append({...})
```



`extract_text()`
	这个函数把 `type == "text"` 的块挑出来，取它们的正文，用换行拼接成纯字符串


``` text
用户提问
└─ agent_loop（主代理）
     └─ 主代理决定调用 task 工具
          └─ execute_tool(block, TOOL_HANDLERS)   ← 第一次：dispatch 到 task
               └─ handler 就是 run_subagent(prompt)
                    └─ run_subagent 自己的 loop 开始跑
                         └─ 子代理决定调用 bash/read/...
                              └─ execute_tool(block, SUB_HANDLERS)   ← 第二次：嵌套调用
```



## 设计决策

### 子代理从全新 Messages 开始
子 Agent 只收到被委派的 prompt。中间工具调用留在另一份消息列表中，不复制到父对话。

### 只有最终文本返回父循环
父循环收到的是作为 task 结果返回的最终文本，而不是子 Agent 的完整消息列表

### 子 Agent 没有 task 工具
子 Agent 的工具集中不包含 task，因此本章只有一层委派。