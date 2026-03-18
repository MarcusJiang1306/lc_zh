# 前端概述 (Frontend Overview)

使用来自 LangChain 代理的实时流式传输构建生成式 UI

为使用 createAgent 创建的代理构建丰富、交互式的前端。这些模式涵盖了从基本消息渲染到高级工作流（如人在环中审批和时间旅行调试）的所有内容。

## 架构

每种模式都遵循相同的架构：createAgent 后端通过 useStream 钩子将状态流式传输到前端。在后端，createAgent 生成一个编译后的 LangGraph 图，该图公开流式 API。在前端，useStream 钩子连接到该 API 并提供反应式状态 —— 消息、工具调用、中断、历史记录等 —— 您可以使用任何框架渲染这些状态。

```python
from langchain import create_agent
from langgraph.checkpoint.memory import MemorySaver

agent = create_agent(
    model="openai:gpt-5.4",
    tools=[get_weather, search_web],
    checkpointer=MemorySaver(),
)
```

useStream 可用于 React、Vue、Svelte 和 Angular：

```javascript
import { useStream } from "@langchain/react"; // React
import { useStream } from "@langchain/vue"; // Vue
import { useStream } from "@langchain/svelte"; // Svelte
import { useStream } from "@langchain/angular"; // Angular
```

## 模式

### 渲染消息和输出

## Markdown 消息

解析并渲染流式 Markdown，具有适当的格式和代码高亮。

## 结构化输出

将类型化的代理响应渲染为自定义 UI 组件，而不是纯文本。

## 推理令牌

在可折叠块中显示模型思考过程。

## 生成式 UI

使用 json-render 从自然语言提示渲染 AI 生成的用户界面。

### 显示代理操作

## 工具调用

将工具调用显示为带有加载和错误状态的丰富、类型安全的 UI 卡片。

## 人在环中

暂停代理以进行人工审核，具有批准、拒绝和编辑工作流。

### 管理对话

## 分支聊天

编辑消息、重新生成响应并导航对话分支。

## 消息队列

在代理顺序处理消息时队列多个消息。

### 高级流式传输

## 加入和重新加入流

断开并重新连接到运行中的代理流，而不会丢失进度。

## 时间旅行

检查、导航并从对话历史中的任何检查点恢复。

## 集成

useStream 与 UI 无关。您可以将其与任何 UI 组件库一起使用：

## AI Elements

可组合的、基于 shadcn/ui 的组件 —— Conversation、Message、Tool、Reasoning、PromptInput 等。组件以您拥有的源文件形式提供。

## assistant-ui

无头 React 框架，具有线程管理、消息分支和现成的 <Thread /> 组件。通过 useExternalStoreRuntime 连接。