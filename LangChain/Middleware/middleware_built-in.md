# 内置中间件 (Prebuilt middleware)

常见代理用例的内置中间件

LangChain 和 Deep Agents 为常见用例提供了内置中间件。每个中间件都已准备好投入生产使用，并可根据您的具体需求进行配置。

## 提供者无关的中间件

以下中间件适用于任何 LLM 提供者：

| 中间件 | 描述 |
| --- | --- |
| 摘要（Summarization） | 当接近令牌限制时自动总结对话历史。 |
| 人在环中（Human-in-the-loop） | 暂停执行以等待人工批准工具调用。 |
| 模型调用限制（Model call limit） | 限制模型调用次数以防止过度成本。 |
| 工具调用限制（Tool call limit） | 通过限制调用次数来控制工具执行。 |
| 模型回退（Model fallback） | 当主模型失败时自动回退到替代模型。 |
| PII 检测（PII detection） | 检测和处理个人身份信息（PII）。 |
| 待办事项列表（To-do list） | 为代理配备任务规划和跟踪功能。 |
| LLM 工具选择器（LLM tool selector） | 在调用主模型之前使用 LLM 选择相关工具。 |
| 工具重试（Tool retry） | 自动重试失败的工具调用，使用指数退避策略。 |
| 模型重试（Model retry） | 自动重试失败的模型调用，使用指数退避策略。 |
| LLM 工具模拟器（LLM tool emulator） | 使用 LLM 模拟工具执行以进行测试。 |
| 上下文编辑（Context editing） | 通过修剪或清除工具使用来管理对话上下文。 |
| Shell 工具（Shell tool） | 向代理公开持久的 shell 会话以执行命令。 |
| 文件搜索（File search） | 提供对文件系统文件的 Glob 和 Grep 搜索工具。 |
| 文件系统（Filesystem） | 为代理提供文件系统，用于存储上下文和长期记忆。 |
| 子代理（Subagent） | 添加生成子代理的能力。 |

### 摘要（Summarization）

当接近令牌限制时自动总结对话历史，保留最近的消息同时压缩旧的上下文。摘要对于以下情况很有用：

* 超过上下文窗口的长时间对话。
* 具有广泛历史的多轮对话。
* 保留完整对话上下文很重要的应用程序。

API 参考：SummarizationMiddleware

```python
from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware

agent = create_agent(
    model="gpt-4.1",
    tools=[your_weather_tool, your_calculator_tool],
    middleware=[
        SummarizationMiddleware(
            model="gpt-4.1-mini",
            trigger=("tokens", 4000),
            keep=("messages", 20),
        ),
    ],
)
```

### 人在环中（Human-in-the-loop）

在工具执行之前暂停代理执行，以等待人工批准、编辑或拒绝工具调用。人在环中对于以下情况很有用：

* 需要人工批准的高风险操作（例如数据库写入、金融交易）。
* 强制要求人工监督的合规工作流程。
* 人工反馈引导代理的长时间对话。

API 参考：HumanInTheLoopMiddleware

人在环中中间件需要一个检查点来在中断期间维护状态。

```python
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver

def your_read_email_tool(email_id: str) -> str:
    """Mock function to read an email by its ID."""
    return f"Email content for ID: {email_id}"

def your_send_email_tool(recipient: str, subject: str, body: str) -> str:
    """Mock function to send an email."""
    return f"Email sent to {recipient} with subject '{subject}'"

agent = create_agent(
    model="gpt-4.1",
    tools=[your_read_email_tool, your_send_email_tool],
    checkpointer=InMemorySaver(),
    middleware=[
        HumanInTheLoopMiddleware(
            interrupt_on={
                "your_send_email_tool": {
                    "allowed_decisions": ["approve", "edit", "reject"],
                },
                "your_read_email_tool": False,
            }
        ),
    ],
)
```

有关完整示例、配置选项和集成模式，请参阅人在环中文档。

### 模型调用限制（Model call limit）

限制模型调用次数以防止无限循环或过度成本。模型调用限制对于以下情况很有用：

* 防止失控代理进行过多的 API 调用。
* 在生产部署中实施成本控制。
* 在特定调用预算内测试代理行为。

API 参考：ModelCallLimitMiddleware

```python
from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware
from langgraph.checkpoint.memory import InMemorySaver

agent = create_agent(
    model="gpt-4.1",
    checkpointer=InMemorySaver(),  # 线程限制所需
    tools=[],
    middleware=[
        ModelCallLimitMiddleware(
            thread_limit=10,
            run_limit=5,
            exit_behavior="end",
        ),
    ],
)
```

### 工具调用限制（Tool call limit）

通过限制工具调用次数来控制代理执行，无论是全局所有工具还是特定工具。工具调用限制对于以下情况很有用：

* 防止对昂贵的外部 API 进行过度调用。
* 限制网络搜索或数据库查询。
* 对特定工具使用实施速率限制。
* 防止失控的代理循环。

API 参考：ToolCallLimitMiddleware

```python
from langchain.agents import create_agent
from langchain.agents.middleware import ToolCallLimitMiddleware

agent = create_agent(
    model="gpt-4.1",
    tools=[search_tool, database_tool],
    middleware=[
        # 全局限制
        ToolCallLimitMiddleware(thread_limit=20, run_limit=10),
        # 工具特定限制
        ToolCallLimitMiddleware(
            tool_name="search",
            thread_limit=5,
            run_limit=3,
        ),
    ],
)
```

### 模型回退（Model fallback）

当主模型失败时自动回退到替代模型。模型回退对于以下情况很有用：

* 构建能够处理模型中断的弹性代理。
* 通过回退到更便宜的模型来优化成本。
* 跨 OpenAI、Anthropic 等提供者的冗余。

API 参考：ModelFallbackMiddleware

```python
from langchain.agents import create_agent
from langchain.agents.middleware import ModelFallbackMiddleware

agent = create_agent(
    model="gpt-4.1",
    tools=[],
    middleware=[
        ModelFallbackMiddleware(
            "gpt-4.1-mini",
            "claude-3-5-sonnet-20241022",
        ),
    ],
)
```

### PII 检测（PII detection）

使用可配置策略检测和处理对话中的个人身份信息（PII）。PII 检测对于以下情况很有用：

* 具有合规要求的医疗和金融应用程序。
* 需要清理日志的客户服务代理。
* 处理敏感用户数据的任何应用程序。

API 参考：PIIMiddleware

```python
from langchain.agents import create_agent
from langchain.agents.middleware import PIIMiddleware

agent = create_agent(
    model="gpt-4.1",
    tools=[],
    middleware=[
        PIIMiddleware("email", strategy="redact", apply_to_input=True),
        PIIMiddleware("credit_card", strategy="mask", apply_to_input=True),
    ],
)
```

#### 自定义 PII 类型

您可以通过提供 detector 参数来创建自定义 PII 类型。这允许您检测超出内置类型的特定于您用例的模式。创建自定义检测器的三种方法：

1. 正则表达式模式字符串 - 简单的模式匹配
2. 自定义函数 - 带有验证的复杂检测逻辑

```python
from langchain.agents import create_agent
from langchain.agents.middleware import PIIMiddleware
import re

# 方法 1：正则表达式模式字符串
agent1 = create_agent(
    model="gpt-4.1",
    tools=[],
    middleware=[
        PIIMiddleware(
            "api_key",
            detector=r"sk-[a-zA-Z0-9]{32}",
            strategy="block",
        ),
    ],
)

# 方法 2：编译的正则表达式模式
agent2 = create_agent(
    model="gpt-4.1",
    tools=[],
    middleware=[
        PIIMiddleware(
            "phone_number",
            detector=re.compile(r"\+?\d{1,3}[\s.-]?\d{3,4}[\s.-]?\d{4}"),
            strategy="mask",
        ),
    ],
)

# 方法 3：自定义检测器函数
def detect_ssn(content: str) -> list[dict[str, str | int]]:
    """检测 SSN 并验证。返回带有 'text'、'start' 和 'end' 键的字典列表。"""
    import re
    matches = []
    pattern = r"\d{3}-\d{2}-\d{4}"
    for match in re.finditer(pattern, content):
        ssn = match.group(0)
        # 验证：前 3 位数字不应为 000、666 或 900-999
        first_three = int(ssn[:3])
        if first_three not in [0, 666] and not (900 <= first_three <= 999):
            matches.append({
                "text": ssn,
                "start": match.start(),
                "end": match.end(),
            })
    return matches

agent3 = create_agent(
    model="gpt-4.1",
    tools=[],
    middleware=[
        PIIMiddleware(
            "ssn",
            detector=detect_ssn,
            strategy="hash",
        ),
    ],
)
```

自定义检测器函数签名：检测器函数必须接受一个字符串（内容）并返回匹配项：返回带有 text、start 和 end 键的字典列表：

```python
def detector(content: str) -> list[dict[str, str | int]]:
    return [
        {"text": "matched_text", "start": 0, "end": 12},
        # ... 更多匹配项
    ]
```

对于自定义检测器：

* 对于简单模式，使用正则表达式字符串
* 当您需要标志（例如，不区分大小写的匹配）时，使用 RegExp 对象
* 当您需要超出模式匹配的验证逻辑时，使用自定义函数
* 自定义函数让您完全控制检测逻辑，可以实现复杂的验证规则

### 待办事项列表（To-do list）

为代理配备任务规划和跟踪功能，以处理复杂的多步骤任务。待办事项列表对于以下情况很有用：

* 需要跨多个工具协调的复杂多步骤任务。
* 进度可见性很重要的长时间运行操作。

此中间件自动为代理提供 write_todos 工具和系统提示，以指导有效的任务规划。

API 参考：TodoListMiddleware

```python
from langchain.agents import create_agent
from langchain.agents.middleware import TodoListMiddleware

agent = create_agent(
    model="gpt-4.1",
    tools=[read_file, write_file, run_tests],
    middleware=[TodoListMiddleware()],
)
```

### LLM 工具选择器（LLM tool selector）

在调用主模型之前使用 LLM 智能选择相关工具。LLM 工具选择器对于以下情况很有用：

* 具有许多工具（10+）的代理，其中大多数与每个查询无关。
* 通过过滤无关工具来减少令牌使用。
* 提高模型的专注度和准确性。

此中间件使用结构化输出来询问 LLM 哪些工具与当前查询最相关。结构化输出模式定义了可用的工具名称和描述。模型提供商通常会在后台将此结构化输出信息添加到系统提示中。
API 参考：LLMToolSelectorMiddleware

```python
from langchain.agents import create_agent
from langchain.agents.middleware import LLMToolSelectorMiddleware

agent = create_agent(
    model="gpt-4.1",
    tools=[tool1, tool2, tool3, tool4, tool5, ...],
    middleware=[
        LLMToolSelectorMiddleware(
            model="gpt-4.1-mini",
            max_tools=3,
            always_include=["search"],
        ),
    ],
)
```

### 工具重试（Tool retry）

自动重试失败的工具调用，使用可配置的指数退避策略。工具重试对于以下情况很有用：

* 处理外部 API 调用中的临时失败。
* 提高依赖网络的工具的可靠性。
* 构建能够优雅处理临时错误的弹性代理。

API 参考：ToolRetryMiddleware

```python
from langchain.agents import create_agent
from langchain.agents.middleware import ToolRetryMiddleware

agent = create_agent(
    model="gpt-4.1",
    tools=[search_tool, database_tool],
    middleware=[
        ToolRetryMiddleware(
            max_retries=3,
            backoff_factor=2.0,
            initial_delay=1.0,
        ),
    ],
)
```

### 模型重试（Model retry）

自动重试失败的模型调用，使用可配置的指数退避策略。模型重试对于以下情况很有用：

* 处理模型 API 调用中的临时失败。
* 提高依赖网络的模型请求的可靠性。
* 构建能够优雅处理临时模型错误的弹性代理。

API 参考：ModelRetryMiddleware

```python
from langchain.agents import create_agent
from langchain.agents.middleware import ModelRetryMiddleware

agent = create_agent(
    model="gpt-4.1",
    tools=[search_tool, database_tool],
    middleware=[
        ModelRetryMiddleware(
            max_retries=3,
            backoff_factor=2.0,
            initial_delay=1.0,
        ),
    ],
)
```

### LLM 工具模拟器（LLM tool emulator）

使用 LLM 模拟工具执行以进行测试，将实际工具调用替换为 AI 生成的响应。LLM 工具模拟器对于以下情况很有用：

* 在不执行实际工具的情况下测试代理行为。
* 当外部工具不可用或昂贵时开发代理。
* 在实现实际工具之前原型化代理工作流程。

API 参考：LLMToolEmulator

```python
from langchain.agents import create_agent
from langchain.agents.middleware import LLMToolEmulator

agent = create_agent(
    model="gpt-4.1",
    tools=[get_weather, search_database, send_email],
    middleware=[
        LLMToolEmulator(),  # 模拟所有工具
    ],
)
```

### 上下文编辑（Context editing）

当达到令牌限制时，通过清除较旧的工具调用输出来管理对话上下文，同时保留最近的结果。这有助于在有许多工具调用的长对话中保持上下文窗口的可管理性。上下文编辑对于以下情况很有用：

* 有许多工具调用且超出令牌限制的长对话
* 通过删除不再相关的旧工具输出来减少令牌成本
* 在上下文中仅保留最近的 N 个工具结果

API 参考：ContextEditingMiddleware, ClearToolUsesEdit

```python
from langchain.agents import create_agent
from langchain.agents.middleware import ContextEditingMiddleware, ClearToolUsesEdit

agent = create_agent(
    model="gpt-4.1",
    tools=[],
    middleware=[
        ContextEditingMiddleware(
            edits=[
                ClearToolUsesEdit(
                    trigger=100000,
                    keep=3,
                ),
            ],
        ),
    ],
)
```

### Shell 工具（Shell tool）

向代理公开持久的 shell 会话以执行命令。Shell 工具中间件对于以下情况很有用：

* 需要执行系统命令的代理
* 开发和部署自动化任务
* 测试和验证工作流程
* 文件系统操作和脚本执行

安全考虑：使用适当的执行策略（HostExecutionPolicy、DockerExecutionPolicy 或 CodexSandboxExecutionPolicy）以匹配您的部署的安全要求。

限制：持久 shell 会话目前不支持中断（人在环中）。我们预计将来会添加对此的支持。

API 参考：ShellToolMiddleware

```python
from langchain.agents import create_agent
from langchain.agents.middleware import (
    ShellToolMiddleware,
    HostExecutionPolicy,
)

agent = create_agent(
    model="gpt-4.1",
    tools=[search_tool],
    middleware=[
        ShellToolMiddleware(
            workspace_root="/workspace",
            execution_policy=HostExecutionPolicy(),
        ),
    ],
)
```

### 文件搜索（File search）

在文件系统上提供 Glob 和 Grep 搜索工具。文件搜索中间件对于以下情况很有用：

* 代码探索和分析
* 按名称模式查找文件
* 使用正则表达式搜索代码内容
* 需要文件发现的大型代码库

API 参考：FilesystemFileSearchMiddleware

```python
from langchain.agents import create_agent
from langchain.agents.middleware import FilesystemFileSearchMiddleware

agent = create_agent(
    model="gpt-4.1",
    tools=[],
    middleware=[
        FilesystemFileSearchMiddleware(
            root_path="/workspace",
            use_ripgrep=True,
        ),
    ],
)
```

### 文件系统中间件（Filesystem middleware）

上下文工程是构建有效代理的主要挑战。当使用返回可变长度结果的工具（例如，web_search 和 RAG）时，这尤其困难，因为长工具结果会迅速填满您的上下文窗口。Deep Agents 的 FilesystemMiddleware 提供了四个工具，用于与短期和长期记忆交互：

* ls：列出文件系统中的文件
* read_file：读取整个文件或文件的特定行数
* write_file：向文件系统写入新文件
* edit_file：编辑文件系统中的现有文件

```python
from langchain.agents import create_agent
from deepagents.middleware.filesystem import FilesystemMiddleware

# FilesystemMiddleware 默认包含在 create_deep_agent 中
# 如果构建自定义代理，您可以自定义它
agent = create_agent(
    model="claude-sonnet-4-6",
    middleware=[
        FilesystemMiddleware(
            backend=None,  # 可选：自定义后端（默认为 StateBackend）
            system_prompt="Write to the filesystem when...",  # 可选的系统提示自定义添加
            custom_tool_descriptions={
                "ls": "Use the ls tool when...",
                "read_file": "Use the read_file tool to..."
            }  # 可选：文件系统工具的自定义描述
        ),
    ],
)
```

#### 短期 vs 长期文件系统

默认情况下，这些工具写入图状态中的本地“文件系统”。要启用跨线程的持久存储，请配置一个 CompositeBackend，将特定路径（如 /memories/）路由到 StoreBackend。

```python
from langchain.agents import create_agent
from deepagents.middleware import FilesystemMiddleware
from deepagents.backends import CompositeBackend, StateBackend, StoreBackend
from langgraph.store.memory import InMemoryStore

store = InMemoryStore()

agent = create_agent(
    model="claude-sonnet-4-6",
    store=store,
    middleware=[
        FilesystemMiddleware(
            backend=lambda rt: CompositeBackend(
                default=StateBackend(rt),
                routes={"/memories/": StoreBackend(rt)}
            ),
            custom_tool_descriptions={
                "ls": "Use the ls tool when...",
                "read_file": "Use the read_file tool to..."
            }  # 可选：文件系统工具的自定义描述
        ),
    ],
)
```

当您配置带有 StoreBackend 的 CompositeBackend 用于 /memories/ 时，任何带有 /memories/ 前缀的文件都会保存到持久存储中，并在不同线程中存活。没有此前缀的文件保持在临时状态存储中。

### 子代理（Subagent）

将任务移交给子代理可以隔离上下文，在仍然深入处理任务的同时保持主（监督）代理的上下文窗口清洁。Deep Agents 的子代理中间件允许您通过任务工具提供子代理。

```python
from langchain.tools import tool
from langchain.agents import create_agent
from deepagents.middleware.subagents import SubAgentMiddleware

@tool
def get_weather(city: str) -> str:
    """Get the weather in a city."""
    return f"The weather in {city} is sunny."

agent = create_agent(
    model="claude-sonnet-4-6",
    middleware=[
        SubAgentMiddleware(
            default_model="claude-sonnet-4-6",
            default_tools=[],
            subagents=[
                {
                    "name": "weather",
                    "description": "This subagent can get weather in cities.",
                    "system_prompt": "Use the get_weather tool to get the weather in a city.",
                    "tools": [get_weather],
                    "model": "gpt-4.1",
                    "middleware": [],
                }
            ],
        )
    ],
)
```

子代理由名称、描述、系统提示和工具定义。您还可以为子代理提供自定义模型或额外的中间件。当您希望给子代理一个额外的状态键以与主代理共享时，这特别有用。对于更复杂的用例，您还可以提供自己的预构建 LangGraph 图作为子代理。

```python
from langchain.agents import create_agent
from deepagents.middleware.subagents import SubAgentMiddleware
from deepagents import CompiledSubAgent
from langgraph.graph import StateGraph

# 创建自定义 LangGraph 图
def create_weather_graph():
    workflow = StateGraph(...)  # 构建您的自定义图
    return workflow.compile()

weather_graph = create_weather_graph()

# 将其包装在 CompiledSubAgent 中
weather_subagent = CompiledSubAgent(
    name="weather",
    description="This subagent can get weather in cities.",
    runnable=weather_graph
)

agent = create_agent(
    model="claude-sonnet-4-6",
    middleware=[
        SubAgentMiddleware(
            default_model="claude-sonnet-4-6",
            default_tools=[],
            subagents=[weather_subagent],
        )
    ],
)
```

除了任何用户定义的子代理外，主代理始终可以访问通用子代理。此子代理具有与主代理相同的指令和它可以访问的所有工具。通用子代理的主要目的是上下文隔离——主代理可以将复杂任务委托给此子代理，并获得简洁的答案，而不会因中间工具调用而膨胀。

## 提供者特定的中间件

这些中间件针对特定的 LLM 提供者进行了优化。有关完整详细信息和示例，请参阅每个提供者的文档。

## Anthropic

为 Claude 模型提供提示缓存、bash 工具、文本编辑器、内存和文件搜索中间件。

## AWS

为 Amazon Bedrock 模型提供提示缓存中间件。

## OpenAI

为 OpenAI 模型提供内容审核中间件。