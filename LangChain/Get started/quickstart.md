# 快速入门

本快速入门将在几分钟内带您从简单设置到功能齐全的 AI 代理。

LangChain Docs MCP 服务器
如果您使用 AI 编码助手或 IDE（例如 Claude Code 或 Cursor），您应该安装 LangChain Docs MCP 服务器以充分利用它。这确保您的代理可以访问最新的 LangChain 文档和示例。

## 要求

对于这些示例，您需要：

* 安装 LangChain 包
* 设置 Claude（Anthropic）账户并获取 API 密钥
* 在终端中设置 ANTHROPIC_API_KEY 环境变量

虽然这些示例使用 Claude，但您可以通过更改代码中的模型名称并设置适当的 API 密钥来使用任何支持的模型。

## 构建基本代理

首先创建一个可以回答问题和调用工具的简单代理。该代理将使用 Claude Sonnet 4.6 作为其语言模型，一个基本的天气函数作为工具，以及一个简单的提示来指导其行为。

```python
from langchain.agents import create_agent

def get_weather(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"

agent = create_agent(
    model="claude-sonnet-4-6",
    tools=[get_weather],
    system_prompt="You are a helpful assistant",
)

# Run the agent
agent.invoke(
    {"messages": [{"role": "user", "content": "what is the weather in sf"}]}
)
```

要了解如何使用 LangSmith 跟踪您的代理，请参阅 LangSmith 文档。

## 构建真实世界的代理

接下来，构建一个实用的天气预报代理，展示关键的生产概念：

1. 详细的系统提示，以获得更好的代理行为
2. 创建与外部数据集成的工具
3. 模型配置以获得一致的响应
4. 结构化输出以获得可预测的结果
5. 对话记忆以实现类似聊天的交互
6. 创建并运行代理以测试功能齐全的代理

让我们逐步完成每个步骤：

1

定义系统提示

系统提示定义了您的代理的角色和行为。保持具体和可操作：

```python
SYSTEM_PROMPT = """You are an expert weather forecaster, who speaks in puns. You have access to two tools: - get_weather_for_location: use this to get the weather for a specific location - get_user_location: use this to get the user's location If a user asks you for the weather, make sure you know the location. If you can tell from the question that they mean wherever they are, use the get_user_location tool to find their location."""
```

2

创建工具

工具允许模型通过调用您定义的函数与外部系统交互。工具可以依赖于运行时上下文，也可以与代理内存交互。

注意下面的 get_user_location 工具如何使用运行时上下文：

```python
from dataclasses import dataclass
from langchain.tools import tool, ToolRuntime

@tool
def get_weather_for_location(city: str) -> str:
    """Get weather for a given city."""
    return f"It's always sunny in {city}!"

@dataclass
class Context:
    """Custom runtime context schema."""
    user_id: str

@tool
def get_user_location(runtime: ToolRuntime[Context]) -> str:
    """Retrieve user information based on user ID."""
    user_id = runtime.context.user_id
    return "Florida" if user_id == "1" else "SF"
```

工具应该有良好的文档：它们的名称、描述和参数名称成为模型提示的一部分。LangChain 的 @tool 装饰器添加元数据并通过 ToolRuntime 参数启用运行时注入。

3

配置您的模型

为您的用例设置具有正确参数的语言模型：

```python
from langchain.chat_models import init_chat_model

model = init_chat_model(
    "claude-sonnet-4-6",
    temperature=0.5,
    timeout=10,
    max_tokens=1000
)
```

根据选择的模型和提供商，初始化参数可能会有所不同；请参考它们的参考页面了解详情。

4

定义响应格式

如果您需要代理响应匹配特定模式，可选择定义结构化响应格式。

```python
from dataclasses import dataclass

# We use a dataclass here, but Pydantic models are also supported.
@dataclass
class ResponseFormat:
    """Response schema for the agent."""
    # A punny response
    punny_response: str
    # Any interesting information about the weather if available
    weather_conditions: str | None = None
```

5

添加内存

向您的代理添加内存以在交互之间保持状态。这允许代理记住以前的对话和上下文。

```python
from langgraph.checkpoint.memory import InMemorySaver

checkpointer = InMemorySaver()
```

在生产环境中，使用持久化检查点将消息历史保存到数据库。有关更多详细信息，请参阅添加和管理内存。

6

创建并运行代理

现在用所有组件组装您的代理并运行它！

```python
from langchain.agents.structured_output import ToolStrategy

agent = create_agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,
    tools=[get_user_location, get_weather_for_location],
    context_schema=Context,
    response_format=ToolStrategy(ResponseFormat),
    checkpointer=checkpointer
)

# `thread_id` is a unique identifier for a given conversation.
config = {"configurable": {"thread_id": "1"}}

response = agent.invoke(
    {"messages": [{"role": "user", "content": "what is the weather outside?"}]},
    config=config,
    context=Context(user_id="1")
)

print(response['structured_response'])
# ResponseFormat(
# punny_response="Florida is still having a 'sun-derful' day! The sunshine is playing 'ray-dio' hits all day long! I'd say it's the perfect weather for some 'solar-bration'! If you were hoping for rain, I'm afraid that idea is all 'washed up' - the forecast remains 'clear-ly' brilliant!",
# weather_conditions="It's always sunny in Florida!"
# )

# Note that we can continue the conversation using the same `thread_id`.
response = agent.invoke(
    {"messages": [{"role": "user", "content": "thank you!"}]},
    config=config,
    context=Context(user_id="1")
)

print(response['structured_response'])
# ResponseFormat(
# punny_response="You're 'thund-erfully' welcome! It's always a 'breeze' to help you stay 'current' with the weather. I'm just 'cloud'-ing around waiting to 'shower' you with more forecasts whenever you need them. Have a 'sun-sational' day in the Florida sunshine!",
# weather_conditions=None
# )
```

要了解如何使用 LangSmith 跟踪您的代理，请参阅 LangSmith 文档。

恭喜！现在您有了一个 AI 代理，可以：

* 理解上下文并记住对话
* 智能使用多个工具
* 以一致的格式提供结构化响应
* 通过上下文处理用户特定信息
* 在交互之间保持对话状态