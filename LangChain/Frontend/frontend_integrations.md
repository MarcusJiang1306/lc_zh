# UI 库集成 (UI-Library integrations)

将任何 React UI 组件库与 @langchain/react 一起使用

来自 @langchain/react 的 useStream 钩子与 UI 无关。它返回纯反应式状态，您可以将其连接到您已经使用的任何组件库。本页面展示了两个流行的库（AI Elements 和 assistant-ui）如何与 useStream 集成，为您提供功能齐全的聊天 UI，只需最少的自定义代码。

## 工作原理

useStream 处理与 LangGraph 连接相关的所有事情：流式消息、线程管理、工具调用状态和重新连接。您选择的库处理视觉层。集成始终具有相同的形式：

```javascript
import { useStream } from "@langchain/react";

function Chat() {
  const stream = useStream({
    apiUrl: "http://localhost:2024",
    assistantId: "agent",
  });
  
  return <YourUILibraryHere messages={stream.messages} onSubmit={stream.submit} />;
}
```

这种分离意味着您可以切换、替换或组合 UI 库，而无需触及任何代理连接代码。

## AI Elements

AI Elements 是一个可组合的、基于 shadcn/ui 的组件库，专为 AI 聊天界面而构建。Conversation、Message、Tool、Reasoning 和 PromptInput 等组件设计为可直接放入任何 React 项目。

克隆并运行完整的 AI Elements 示例，在工作项目中查看工具调用渲染、推理显示、流式消息等。

### 安装

通过 CLI 安装 AI Elements 组件。组件作为源文件直接添加到您的项目中（shadcn/ui 注册表风格）：

```bash
bunx ai-elements@latest add conversation message prompt-input tool reasoning suggestion
```

### 连接 useStream

直接从 stream.messages 渲染 AI Elements 组件。每个 LangChain BaseMessage 映射到一个组件：

```javascript
import { useStream } from "@langchain/react";
import { HumanMessage, AIMessage } from "@langchain/core/messages";
import { Conversation, ConversationContent, ConversationScrollButton, } from "@/components/ai-elements/conversation";
import { Message, MessageContent, MessageResponse } from "@/components/ai-elements/message";
import { Tool, ToolHeader, ToolContent, ToolInput, ToolOutput } from "@/components/ai-elements/tool";
import { Reasoning, ReasoningTrigger, ReasoningContent } from "@/components/ai-elements/reasoning";
import { PromptInput, PromptInputBody, PromptInputTextarea, PromptInputFooter, PromptInputSubmit, } from "@/components/ai-elements/prompt-input";

export function Chat() {
  const stream = useStream({
    apiUrl: "http://localhost:2024",
    assistantId: "agent",
  });
  
  return (
    <div className="flex flex-col h-dvh">
      <Conversation className="flex-1">
        <ConversationContent>
          {stream.messages.map((msg, i) => {
            if (HumanMessage.isInstance(msg)) {
              return (
                <Message key={i} from="user">
                  <MessageContent>{msg.content as string}</MessageContent>
                </Message>
              );
            }
            
            if (AIMessage.isInstance(msg)) {
              return (
                <div key={i}>
                  {/* 当模型发出思考令牌时渲染推理块 */}
                  <Reasoning>
                    <ReasoningTrigger />
                    <ReasoningContent>{getReasoningText(msg)}</ReasoningContent>
                  </Reasoning>
                  
                  {/* 渲染内联工具调用 */}
                  {getToolCalls(msg).map((tc) => (
                    <Tool key={tc.id} defaultOpen>
                      <ToolHeader type={`tool-${tc.name}`} state={tc.state} />
                      <ToolContent>
                        <ToolInput input={tc.args} />
                        {tc.output && <ToolOutput output={tc.output} errorText={undefined} />}
                      </ToolContent>
                    </Tool>
                  ))}
                  
                  {/* 渲染文本响应 */}
                  <Message from="assistant">
                    <MessageContent>
                      <MessageResponse>{getTextContent(msg)}</MessageResponse>
                    </MessageContent>
                  </Message>
                </div>
              );
            }
          })}
        </ConversationContent>
        <ConversationScrollButton />
      </Conversation>
      
      <PromptInput
        onSubmit={({ text }) =>
          stream.submit({
            messages: [{ type: "human", content: text }],
          })
        }
      >
        <PromptInputBody>
          <PromptInputTextarea placeholder="Ask me something..." />
        </PromptInputBody>
        <PromptInputFooter>
          <PromptInputSubmit status={stream.isLoading ? "streaming" : "ready"} />
        </PromptInputFooter>
      </PromptInput>
    </div>
  );
}
```

AI Elements 适用于任何 React 设置 — Vite、Next.js 或 Remix。组件作为源文件在您的项目中提供，因此您可以自由定制它们，而无需分叉库。

## assistant-ui

assistant-ui 是一个用于 AI 聊天的无头 React UI 框架。它提供完整的运行时层 — 线程管理、消息分支、附件处理 — 通过 useExternalStoreRuntime 适配器连接到 useStream。

克隆并运行完整的 assistant-ui 示例，查看通过 useExternalStoreRuntime 连接到 LangChain 代理的 Claude 风格聊天界面。

### 安装

```bash
bun add @assistant-ui/react @assistant-ui/react-markdown
```

### 连接 useStream

useExternalStoreRuntime 适配器将 stream.messages 桥接到 assistant-ui 运行时。将其传递给 AssistantRuntimeProvider，然后使用任何 assistant-ui 线程组件：

```javascript
import { useCallback, useMemo } from "react";
import { AssistantRuntimeProvider, useExternalStoreRuntime, type AppendMessage, type ThreadMessageLike, } from "@assistant-ui/react";
import { useStream } from "@langchain/react";
import { Thread } from "@assistant-ui/react";

export function Chat() {
  const stream = useStream({
    apiUrl: "http://localhost:2024",
    assistantId: "agent",
  });
  
  const onNew = useCallback(
    async (message: AppendMessage) => {
      const text = message.content
        .filter((c) => c.type === "text")
        .map((c) => c.text)
        .join("");
      
      await stream.submit({
        messages: [{ type: "human", content: text }],
      });
    },
    [stream],
  );
  
  // 将 LangChain 消息转换为 assistant-ui 的 ThreadMessageLike 格式
  const messages = useMemo(() => toThreadMessages(stream.messages), [stream.messages]);
  
  const runtime = useExternalStoreRuntime<ThreadMessageLike>({
    messages,
    onNew,
    onCancel: () => stream.stop(),
    convertMessage: (m) => m,
  });
  
  return (
    <AssistantRuntimeProvider runtime={runtime}>
      <Thread />
    </AssistantRuntimeProvider>
  );
}
```

assistant-ui 通过 <Thread /> 开箱即用提供完整的线程 UI，包括消息列表、编写器和滚动管理。通过覆盖组件插槽来自定义各个部分 — 消息、工具 UI、附件。

## 选择库

两个库都以相同的方式连接到 useStream。选择取决于您需要多少控制：

| AI Elements | assistant-ui |
| --- | --- |
| 风格 | 可组合组件（shadcn/ui） | 无头插槽 + 默认主题 |
| 定制 | 直接编辑源文件 | 覆盖组件插槽 |
| 工具调用 UI | Tool / ToolHeader / ToolOutput | 通过插槽自定义工具 UI |
| 推理显示 | Reasoning / ReasoningContent | 通过消息插槽自定义 |
| 线程管理 | useStream + 手动状态 | 通过 AssistantRuntimeProvider 内置 |
| 最适合 | 具有现有设计系统的项目 | 功能齐全的聊天，最少设置 |

两者都适用于任何与 @langchain/react 兼容的代理后端 — createAgent、createDeepAgent 或任何自定义 LangGraph 图。