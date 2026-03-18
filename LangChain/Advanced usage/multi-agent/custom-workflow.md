# 自定义工作流

在自定义工作流架构中，你使用 LangGraph 定义自己的自定义执行流程。你对图结构拥有完全控制权——包括顺序步骤、条件分支、循环和并行执行。

## 关键特征

- 对图结构的完全控制
- 混合确定性逻辑与智能体行为
- 支持顺序步骤、条件分支、循环和并行执行
- 将其他模式作为节点嵌入到工作流中

## 何时使用

当标准模式（子智能体、技能等）不符合你的要求、你需要混合确定性逻辑与智能体行为，或者你的用例需要复杂路由或多阶段处理时，使用自定义工作流。工作流中的每个节点都可以是一个简单函数、LLM 调用或具有工具的完整智能体。你还可以在自定义工作流中组合其他架构——例如，将多智能体系统嵌入为单个节点。有关自定义工作流的完整示例，请参阅下面的教程。

## 教程：构建具有路由的多源知识库

路由器模式是自定义工作流的一个示例。本教程介绍了构建一个路由器，并行查询 GitHub、Notion 和 Slack，然后综合结果。

## 基本实现

核心见解是你可以在任何 LangGraph 节点中直接调用 LangChain 智能体，结合自定义工作流的灵活性和预构建智能体的便利性：

```python
from langchain.agents import create_agent
from langgraph.graph import StateGraph, START, END

agent = create_agent(model="openai:gpt-4.1", tools=[...])

def agent_node(state: State) -> dict:
    """调用 LangChain 智能体的 LangGraph 节点。"""
    result = agent.invoke({
        "messages": [{"role": "user", "content": state["query"]}]
    })
    return {"answer": result["messages"][-1].content}

# 构建简单的工作流
workflow = (
    StateGraph(State)
    .add_node("agent", agent_node)
    .add_edge(START, "agent")
    .add_edge("agent", END)
    .compile()
)
```

## 示例：RAG 管道

一个常见用例是将检索与智能体结合。此示例构建一个 WNBA 统计助手，从知识库检索并可以获取实时新闻。
