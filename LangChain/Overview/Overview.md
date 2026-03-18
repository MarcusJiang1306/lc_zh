# LangChain 概述

LangChain 是一个开源框架，具有预构建的代理架构和适用于任何模型或工具的集成，因此您可以构建能够随着生态系统发展而快速适应的代理。

LangChain 是开始构建完全自定义的、由 LLM 驱动的代理和应用程序的简单方法。仅需不到 10 行代码，您就可以连接到 OpenAI、Anthropic、Google 等。LangChain 提供预构建的代理架构和模型集成，帮助您快速开始并将 LLM 无缝集成到您的代理和应用程序中。

## LangChain vs. LangGraph vs. Deep Agents
如果您想构建代理，我们建议您从 Deep Agents 开始，它提供了"开箱即用"的功能，包括现代特性，如长对话的自动压缩、虚拟文件系统和用于管理和隔离上下文的子代理生成。

Deep Agents 是 LangChain 代理的实现。如果您不需要这些功能，或者想为您的代理和自主应用程序自定义自己的功能，请从 LangChain 开始。

当您有更高级的需求，需要确定性和代理工作流的组合以及大量自定义时，请使用 LangGraph，我们的低级代理编排框架和运行时。

LangChain 代理构建在 LangGraph 之上，以提供持久执行、流式传输、人在环、持久性等功能。对于基本的 LangChain 代理使用，您不需要了解 LangGraph。如果您想快速构建代理和自主应用程序，我们建议您使用 LangChain。

## 创建代理

```python
# pip install -qU langchain "langchain[anthropic]"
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

请参阅安装说明和快速入门指南，开始构建您自己的代理和应用程序。

使用 LangSmith 跟踪请求、调试代理行为并评估输出。设置 LANGSMITH_TRACING=true 和您的 API 密钥即可开始。

## 核心优势

### 标准模型接口
不同提供商有独特的 API 用于与模型交互，包括响应格式。LangChain 标准化了您与模型的交互方式，使您可以无缝切换提供商并避免锁定。

### 易于使用、高度灵活的代理
LangChain 的代理抽象设计便于快速开始，让您在不到 10 行代码中构建简单的代理。但它也提供了足够的灵活性，允许您进行所有您想要的上下文工程。

### 构建在 LangGraph 之上
LangChain 的代理构建在 LangGraph 之上。这使我们能够利用 LangGraph 的持久执行、人在环支持、持久性等功能。

### 使用 LangSmith 调试
通过可视化工具获得对复杂代理行为的深入了解，这些工具可以跟踪执行路径、捕获状态转换并提供详细的运行时指标。