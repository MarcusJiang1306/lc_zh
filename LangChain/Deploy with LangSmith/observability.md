# LangSmith 可观测性

当您使用 LangChain 构建和运行代理时，您需要了解它们的行为：它们调用哪些工具，生成什么提示，以及如何做出决策。使用 create_agent 构建的 LangChain 代理通过 LangSmith 自动支持追踪，LangSmith 是一个用于捕获、调试、评估和监控 LLM 应用程序行为的平台。追踪记录了代理执行的每一步，从初始用户输入到最终响应，包括所有工具调用、模型交互和决策点。这些执行数据帮助您调试问题、评估不同输入的性能以及监控生产环境中的使用模式。本指南向您展示如何为 LangChain 代理启用追踪并使用 LangSmith 分析其执行。

## 前提条件

在开始之前，请确保您拥有以下内容：

* LangSmith 账户：在 smith.langchain.com 注册（免费）或登录。
* LangSmith API 密钥：按照创建 API 密钥指南操作。

## 启用追踪

所有 LangChain 代理自动支持 LangSmith 追踪。要启用它，请设置以下环境变量：

```
export LANGSMITH_TRACING=true
export LANGSMITH_API_KEY=<your-api-key>
```

## 快速开始

将追踪记录到 LangSmith 不需要额外的代码。只需像平常一样运行您的代理代码：

```python
from langchain.agents import create_agent

def send_email(to: str, subject: str, body: str):
    """Send an email to a recipient."""
    # ... email sending logic
    return f"Email sent to {to}"

def search_web(query: str):
    """Search the web for information."""
    # ... web search logic
    return f"Search results for: {query}"

agent = create_agent(
    model="gpt-4.1",
    tools=[send_email, search_web],
    system_prompt="You are a helpful assistant that can send emails and search the web."
)

# Run the agent - all steps will be traced automatically
response = agent.invoke(
    {"messages": [{"role": "user", "content": "Search for the latest AI news and email a summary to john@example.com"}]}
)
```

默认情况下，追踪将记录到名为 default 的项目中。要配置自定义项目名称，请参见记录到项目。

## 选择性追踪

您可以选择使用 LangSmith 的 tracing_context 上下文管理器追踪特定调用或应用程序部分：

```python
import langsmith as ls

# This WILL be traced
with ls.tracing_context(enabled=True):
    agent.invoke({"messages": [{"role": "user", "content": "Send a test email to alice@example.com"}]})

# This will NOT be traced (if LANGSMITH_TRACING is not set)
agent.invoke({"messages": [{"role": "user", "content": "Send another email"}]})
```

## 记录到项目

## 向追踪添加元数据

您可以使用自定义元数据和标签注释您的追踪：

```python
response = agent.invoke(
    {"messages": [{"role": "user", "content": "Send a welcome email"}]},
    config={
        "tags": ["production", "email-assistant", "v1.0"],
        "metadata": {
            "user_id": "user_123",
            "session_id": "session_456",
            "environment": "production"
        }
    }
)
```

tracing_context 也接受标签和元数据以进行精细控制：

```python
with ls.tracing_context(
    project_name="email-agent-test",
    enabled=True,
    tags=["production", "email-assistant", "v1.0"],
    metadata={"user_id": "user_123", "session_id": "session_456", "environment": "production"}
):
    response = agent.invoke(
        {"messages": [{"role": "user", "content": "Send a welcome email"}]}
    )
```

这些自定义元数据和标签将附加到 LangSmith 中的追踪上。

要了解有关如何使用追踪来调试、评估和监控您的代理的更多信息，请参阅 LangSmith 文档。