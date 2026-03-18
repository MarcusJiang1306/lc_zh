# 人在环 (Human-in-the-Loop)

人在环 (HITL) 中间件允许您为代理工具调用添加人工监督。当模型提出可能需要审查的操作时——例如写入文件或执行 SQL——中间件可以暂停执行并等待决策。它通过根据可配置的策略检查每个工具调用来实现这一点。如果需要干预，中间件会发出中断来停止执行。图形状态使用 LangGraph 的持久层保存，因此执行可以安全地暂停并在稍后恢复。然后，人工决策决定下一步：操作可以按原样批准（approve）、在运行前修改（edit）或通过反馈拒绝（reject）。

## 中断决策类型

中间件定义了三种内置方式，人类可以响应中断：

| 决策类型 | 描述 | 示例用例 |
| --- | --- | --- |
| ✅ approve | 操作按原样批准并执行，无更改。 | 完全按照编写的内容发送电子邮件草稿 |
| ✏️ edit | 工具调用在修改后执行。 | 在发送电子邮件前更改收件人 |
| ❌ reject | 工具调用被拒绝，并向对话添加解释。 | 拒绝电子邮件草稿并解释如何重写它 |

每个工具的可用决策类型取决于您在 interrupt_on 中配置的策略。当多个工具调用同时暂停时，每个操作都需要单独的决策。决策必须按照它们在中断请求中出现的顺序提供。

编辑工具参数时，请保守地进行更改。对原始参数的重大修改可能会导致模型重新评估其方法，并可能多次执行工具或采取意外操作。

## 配置中断

要使用 HITL，请在创建代理时将中间件添加到代理的中间件列表中。您可以使用工具操作到每个操作允许的决策类型的映射来配置它。当工具调用与映射中的操作匹配时，中间件将中断执行。

```python
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(
    model="gpt-4.1",
    tools=[write_file_tool, execute_sql_tool, read_data_tool],
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={
                "write_file": True,  # 允许所有决策（approve、edit、reject）
                "execute_sql": {"allowed_decisions": ["approve", "reject"]},  # 不允许编辑
                # 安全操作，无需批准
                "read_data": False,
            },
            # 中断消息的前缀 - 与工具名称和参数组合形成完整消息
            # 例如，"Tool execution pending approval: execute_sql with query='DELETE FROM...'"
            # 个别工具可以通过在其中断配置中指定 "description" 来覆盖此设置
            description_prefix="Tool execution pending approval",
        ),
    ],
    # 人在环需要检查点来处理中断。
    # 在生产环境中，使用持久检查点如 AsyncPostgresSaver。
    checkpointer=InMemorySaver(),
)
```

您必须配置检查点以在中断之间持久化图形状态。在生产环境中，使用持久检查点如 AsyncPostgresSaver。对于测试或原型设计，使用 InMemorySaver。

调用代理时，传递包含线程 ID 的配置，以将执行与对话线程相关联。有关详细信息，请参阅 LangGraph 中断文档。

## 响应中断

当您调用代理时，它会运行直到完成或引发中断。当中断点与您在 interrupt_on 中配置的策略匹配时，会触发中断。使用 version="v2"，结果是带有 interrupts 属性的 GraphOutput，其中包含需要审查的操作。然后，您可以向审阅者展示这些操作，并在提供决策后恢复执行。

```python
from langgraph.types import Command

# 人在环利用 LangGraph 的持久层。
# 您必须提供线程 ID 以将执行与对话线程相关联，
# 以便对话可以暂停和恢复（这是人审查所需要的）。
config = {"configurable": {"thread_id": "some_id"}}

# 运行图形直到遇到中断。
result = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "Delete old records from the database",
            }
        ]
    },
    config=config,
    version="v2",
)

# result 是带有 .value 和 .interrupts 的 GraphOutput
print(result.interrupts)
# > (
# > Interrupt(
# > value={
# > 'action_requests': [
# > {
# > 'name': 'execute_sql',
# > 'arguments': {'query': 'DELETE FROM records WHERE created_at < NOW() - INTERVAL \'30 days\';'},
# > 'description': 'Tool execution pending approval\n\nTool: execute_sql\nArgs: {...}'
# > }
# > ],
# > 'review_configs': [
# > {
# > 'action_name': 'execute_sql',
# > 'allowed_decisions': ['approve', 'reject']
# > }
# > ]
# > }
# > ),
# > )

# 以批准决策恢复
agent.invoke(
    Command(
        resume={"decisions": [{"type": "approve"}]},  # 或 "reject"
    ),
    config=config,  # 相同的线程 ID 以恢复暂停的对话
    version="v2",
)
```

### 决策类型

* ✅ approve
* ✏️ edit
* ❌ reject

使用 approve 按原样批准工具调用并执行，无更改。

```python
agent.invoke(
    Command(
        # 决策作为列表提供，每个正在审查的操作一个。
        # 决策的顺序必须与中断请求中操作的顺序匹配。
        resume={
            "decisions": [
                {
                    "type": "approve",
                }
            ]
        }
    ),
    config=config,  # 相同的线程 ID 以恢复暂停的对话
    version="v2",
)
```

使用 edit 在执行前修改工具调用。提供带有新工具名称和参数的编辑操作。

```python
agent.invoke(
    Command(
        # 决策作为列表提供，每个正在审查的操作一个。
        # 决策的顺序必须与中断请求中操作的顺序匹配。
        resume={
            "decisions": [
                {
                    "type": "edit",
                    # 带有工具名称和参数的编辑操作
                    "edited_action": {
                        # 要调用的工具名称。
                        # 通常与原始操作相同。
                        "name": "new_tool_name",
                        # 传递给工具的参数。
                        "args": {"key1": "new_value", "key2": "original_value"},
                    }
                }
            ]
        }
    ),
    config=config,  # 相同的线程 ID 以恢复暂停的对话
    version="v2",
)
```

编辑工具参数时，请保守地进行更改。对原始参数的重大修改可能会导致模型重新评估其方法，并可能多次执行工具或采取意外操作。

使用 reject 拒绝工具调用并提供反馈而不是执行。

```python
agent.invoke(
    Command(
        # 决策作为列表提供，每个正在审查的操作一个。
        # 决策的顺序必须与中断请求中操作的顺序匹配。
        resume={
            "decisions": [
                {
                    "type": "reject",
                    # 关于为什么拒绝操作的解释
                    "message": "No, this is wrong because ..., instead do this ...",
                }
            ]
        }
    ),
    config=config,  # 相同的线程 ID 以恢复暂停的对话
    version="v2",
)
```

该消息被添加到对话中作为反馈，以帮助代理理解为什么操作被拒绝以及它应该做什么。

### 多个决策

当多个操作正在审查时，按它们在中断中出现的相同顺序为每个操作提供决策：

```python
{
  "decisions": [
    {"type": "approve"},
    {
      "type": "edit",
      "edited_action": {
        "name": "tool_name",
        "args": {"param": "new_value"}
      }
    },
    {
      "type": "reject",
      "message": "This action is not allowed"
    }
  ]
}
```

## 与人在环一起流式传输

您可以使用 stream() 而不是 invoke() 来在代理运行和处理中断时获得实时更新。使用 stream_mode=['updates', 'messages'] 和 version="v2" 以统一的 v2 格式流式传输代理进度和 LLM 令牌。

```python
from langgraph.types import Command

config = {"configurable": {"thread_id": "some_id"}}

# 流式传输代理进度和 LLM 令牌直到中断
for chunk in agent.stream(
    {"messages": [{"role": "user", "content": "Delete old records from the database"}]},
    config=config,
    stream_mode=["updates", "messages"],
    version="v2",
):
    if chunk["type"] == "messages":
        # LLM 令牌
        token, metadata = chunk["data"]
        if token.content:
            print(token.content, end="", flush=True)
    elif chunk["type"] == "updates":
        # 检查中断
        if "__interrupt__" in chunk["data"]:
            print(f"\n\nInterrupt: {chunk['data']['__interrupt__']}")
            # 人工决策后以流式传输恢复
            for chunk in agent.stream(
                Command(resume={"decisions": [{"type": "approve"}]}),
                config=config,
                stream_mode=["updates", "messages"],
                version="v2",
            ):
                if chunk["type"] == "messages":
                    token, metadata = chunk["data"]
                    if token.content:
                        print(token.content, end="", flush=True)
```

有关流模式的更多详细信息，请参阅流式传输指南。

## 执行生命周期

中间件定义了一个 after_model 钩子，在模型生成响应后但在执行任何工具调用之前运行：

1. 代理调用模型生成响应。
2. 中间件检查响应中的工具调用。
3. 如果任何调用需要人工输入，中间件会构建带有 action_requests 和 review_configs 的 HITLRequest 并调用 interrupt。
4. 代理等待人工决策。
5. 根据 HITLResponse 决策，中间件执行已批准或编辑的调用，为被拒绝的调用合成 ToolMessage，并恢复执行。

## 自定义 HITL 逻辑

对于更专业的工作流，您可以使用中断原语和中间件抽象直接构建自定义 HITL 逻辑。查看上面的执行生命周期，了解如何将中断集成到代理的操作中。