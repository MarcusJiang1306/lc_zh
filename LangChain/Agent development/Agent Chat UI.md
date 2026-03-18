# Agent Chat UI

Agent Chat UI 是一个 Next.js 应用程序，为与任何 LangChain 代理交互提供对话界面。它支持实时聊天、工具可视化以及时间旅行调试和状态分叉等高级功能。Agent Chat UI 与使用 create_agent 创建的代理无缝协作，无论您是在本地运行还是在部署环境（如 LangSmith）中，都能为您的代理提供交互式体验，且设置最小化。Agent Chat UI 是开源的，可以根据您的应用程序需求进行调整。

您可以在 Agent Chat UI 中使用生成式 UI。有关更多信息，请参见使用 LangGraph 实现生成式用户界面。

## 快速开始

最快的开始方式是使用托管版本：

1. 访问 Agent Chat UI
2. 通过输入部署 URL 或本地服务器地址连接您的代理
3. 开始聊天 - UI 将自动检测并渲染工具调用和中断

## 本地开发

对于自定义或本地开发，您可以在本地运行 Agent Chat UI：

```
# 创建一个新的 Agent Chat UI 项目
npx create-agent-chat-app --project-name my-chat-ui
cd my-chat-ui
# 安装依赖并启动
pnpm install
pnpm dev
```

## 连接到您的代理

Agent Chat UI 可以连接到本地和部署的代理。启动 Agent Chat UI 后，您需要配置它以连接到您的代理：

1. Graph ID：输入您的图名称（在 langgraph.json 文件的 graphs 下找到）
2. 部署 URL：您的代理服务器的端点（例如，本地开发的 http://localhost:2024，或您的已部署代理的 URL）
3. LangSmith API 密钥（可选）：添加您的 LangSmith API 密钥（如果您使用本地代理服务器，则不需要）

配置完成后，Agent Chat UI 将自动获取并显示来自您代理的任何中断线程。

Agent Chat UI 内置支持渲染工具调用和工具结果消息。要自定义显示的消息，请参见聊天中隐藏消息。