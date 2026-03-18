# 交接

在交接架构中，行为根据状态动态变化。核心机制：工具更新状态变量（例如 current_step 或 active_agent），该变量在轮次之间持久化，系统读取此变量以调整行为——应用不同的配置（系统提示、工具）或路由到不同的智能体。此模式支持不同智能体之间的交接以及单个智能体内的动态配置更改。

"交接"一词是 OpenAI 创造的，用于使用工具调用（例如 transfer_to_sales_agent）在智能体或状态之间转移控制权。

## 关键特征

- **状态驱动的行为**：行为基于状态变量（例如 current_step 或 active_agent）变化
- **基于工具的转换**：工具更新状态变量以在状态之间移动
- **直接用户交互**：每个状态的配置直接处理用户消息
- **持久状态**：状态在对话轮次之间保持

## 何时使用

当你需要强制执行顺序约束（仅在满足先决条件后解锁功能）、智能体需要在不同状态下直接与用户对话，或者你正在构建多阶段对话流时，使用交接模式。此模式对于需要按特定顺序收集信息的客户支持场景特别有价值——例如，在处理退款之前收集保修 ID。

## 基本实现

核心机制是一个返回 Command 来更新状态的工具，触发转换到新步骤或智能体：

```python
from langchain.tools import tool
from langchain.messages import ToolMessage
from langgraph.types import Command

@tool
def transfer_to_specialist(runtime) -> Command:
    """转移到专家智能体。"""
    return Command(
        update={
            "messages": [
                ToolMessage(
                    content="已转移到专家",
                    tool_call_id=runtime.tool_call_id
                )
            ],
            "current_step": "specialist"  # 触发行为变化
        }
    )
```

**为什么要包含 ToolMessage？** 当 LLM 调用工具时，它期望响应。具有匹配 tool_call_id 的 ToolMessage 完成此请求-响应周期——没有它，对话历史将变得畸形。每当你的交接工具更新消息时，这都是必需的。

有关完整实现，请参阅下面的教程。

## 教程：使用交接构建客户支持

学习如何使用交接模式构建客户支持智能体，其中单个智能体在不同配置之间转换。

## 实现方法

有两种实现交接的方法：带有中间件的单个智能体（一个具有动态配置的智能体）或多个智能体子图（作为图节点的不同智能体）。

### 带有中间件的单个智能体

单个智能体根据状态改变其行为。中间件拦截每个模型调用并动态调整系统提示和可用工具。工具更新状态变量以触发转换：

```python
from langchain.tools import ToolRuntime, tool
from langchain.messages import ToolMessage
from langgraph.types import Command

@tool
def record_warranty_status(
    status: str,
    runtime: ToolRuntime[None, SupportState]
) -> Command:
    """记录保修状态并转换到下一步。"""
    return Command(
        update={
            "messages": [
                ToolMessage(
                    content=f"保修状态已记录：{status}",
                    tool_call_id=runtime.tool_call_id
                )
            ],
            "warranty_status": status,
            "current_step": "specialist"  # 更新状态以触发转换
        }
    )
```

### 多个智能体子图

多个不同的智能体作为图中的单独节点存在。交接工具使用 Command.PARENT 在智能体节点之间导航，以指定接下来执行哪个节点。

子图交接需要仔细的上下文工程。与单个智能体中间件（消息历史自然流动）不同，你必须明确决定哪些消息在智能体之间传递。弄错了，智能体将收到畸形的内容或上下文膨胀。有关此主题的更多信息，请参阅上下文工程。

#### 上下文工程

使用子图交接，你可以精确控制哪些消息在智能体之间流动。这种精度对于维护有效的对话历史和避免可能使下游智能体困惑的上下文膨胀至关重要。

**在交接期间处理上下文**

在智能体之间交接时，你需要确保对话历史保持有效。LLM 期望工具调用与其响应配对，因此当使用 Command.PARENT 移交给另一个智能体时，你必须同时包括：

1. 包含工具调用的 AIMessage（触发交接的消息）
2. 确认交接的 ToolMessage（该工具调用的人工响应）

没有这个配对，接收智能体将看到不完整的对话，并可能产生错误或意外行为。下面的示例假设只调用了交接工具（没有并行工具调用）：

```python
from langchain.messages import AIMessage, ToolMessage
from langchain.tools import tool, ToolRuntime
from langgraph.types import Command

@tool
def transfer_to_sales(
    runtime: ToolRuntime,
) -> Command:
    """转移到销售智能体。"""
    last_ai_message = next(
        msg for msg in reversed(runtime.state["messages"])
        if isinstance(msg, AIMessage)
    )
    transfer_message = ToolMessage(
        content="已转移到销售智能体",
        tool_call_id=runtime.tool_call_id,
    )
    return Command(
        goto="sales_agent",
        update={
            "active_agent": "sales_agent",
            "messages": [last_ai_message, transfer_message],
        },
        graph=Command.PARENT
    )
```

**为什么不传递所有子智能体消息？** 虽然你可以在交接中包含完整的子智能体对话，但这通常会产生问题。接收智能体可能会被不相关的内部推理混淆，并且令牌成本不必要地增加。通过只传递交接对，你保持父图的上下文专注于高级协调。如果接收智能体需要额外的上下文，请考虑在 ToolMessage 内容中总结子智能体的工作，而不是传递原始消息历史。

**将控制权返回给用户**

当将控制权返回给用户（结束智能体的轮次）时，确保最终消息是 AIMessage。这维护了有效的对话历史，并向用户界面发出智能体已完成其工作的信号。

## 实现注意事项

在设计多智能体系统时，请考虑：

- **上下文过滤策略**：每个智能体将接收完整的对话历史、过滤部分还是摘要？不同的智能体可能根据其角色需要不同的上下文。
- **工具语义**：阐明交接工具是仅更新路由状态还是也执行副作用。例如，transfer_to_sales() 是否也应该创建支持工单，还是应该是一个单独的操作？
- **令牌效率**：平衡上下文完整性与令牌成本。随着对话变长，摘要和选择性上下文传递变得更加重要。
