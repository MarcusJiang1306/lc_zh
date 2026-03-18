# 运行时 (Runtime)

## 概述

LangChain 的 create_agent 在底层运行在 LangGraph 的运行时上。LangGraph 公开一个 Runtime 对象，包含以下信息：

1. 上下文：静态信息，如用户 ID、数据库连接或代理调用的其他依赖项
2. 存储：用于长期记忆的 BaseStore 实例
3. 流写入器：用于通过 "custom" 流模式流式传输信息的对象

运行时上下文为您的工具和中间件提供依赖注入。您可以在调用代理时注入运行时依赖项（如数据库连接、用户 ID 或配置），而不是硬编码值或使用全局状态。这使您的工具更易于测试、重用和灵活。

您可以在工具和中间件中访问运行时信息。

## 访问

使用 create_agent 创建代理时，您可以指定 context_schema 来定义存储在代理运行时中的上下文结构。调用代理时，传递 context 参数，包含运行的相关配置：

```python
from dataclasses import dataclass
from langchain.agents import create_agent

@dataclass
class Context:
    user_name: str

agent = create_agent(
    model="gpt-5-nano",
    tools=[...],
    context_schema=Context
)

agent.invoke(
    {"messages": [{"role": "user", "content": "What's my name?"}]},
    context=Context(user_name="John Smith")
)
```

### 在工具中

您可以在工具内部访问运行时信息来：

* 访问上下文
* 读取或写入长期记忆
* 写入自定义流（例如，工具进度/更新）

使用 ToolRuntime 参数在工具内部访问 Runtime 对象。

```python
from dataclasses import dataclass
from langchain.tools import tool, ToolRuntime

@dataclass
class Context:
    user_id: str

@tool
def fetch_user_email_preferences(runtime: ToolRuntime[Context]) -> str:
    """Fetch the user's email preferences from the store."""
    user_id = runtime.context.user_id
    preferences: str = "The user prefers you to write a brief and polite email."
    if runtime.store:
        if memory := runtime.store.get(("users",), user_id):
            preferences = memory.value["preferences"]
    return preferences
```

### 在中间件中

您可以在中间件中访问运行时信息来创建动态提示、修改消息或基于用户上下文控制代理行为。使用 Runtime 参数在节点风格钩子中访问 Runtime 对象。对于包装风格钩子，Runtime 对象可在 ModelRequest 参数内部使用。

```python
from dataclasses import dataclass
from langchain.messages import AnyMessage
from langchain.agents import create_agent, AgentState
from langchain.agents.middleware import dynamic_prompt, ModelRequest, before_model, after_model
from langgraph.runtime import Runtime

@dataclass
class Context:
    user_name: str

# 动态提示
@dynamic_prompt
def dynamic_system_prompt(request: ModelRequest) -> str:
    user_name = request.runtime.context.user_name
    system_prompt = f"You are a helpful assistant. Address the user as {user_name}."
    return system_prompt

# 模型前钩子
@before_model
def log_before_model(state: AgentState, runtime: Runtime[Context]) -> dict | None:
    print(f"Processing request for user: {runtime.context.user_name}")
    return None

# 模型后钩子
@after_model
def log_after_model(state: AgentState, runtime: Runtime[Context]) -> dict | None:
    print(f"Completed request for user: {runtime.context.user_name}")
    return None

agent = create_agent(
    model="gpt-5-nano",
    tools=[...],
    middleware=[dynamic_system_prompt, log_before_model, log_after_model],
    context_schema=Context
)

agent.invoke(
    {"messages": [{"role": "user", "content": "What's my name?"}]},
    context=Context(user_name="John Smith")
)
```