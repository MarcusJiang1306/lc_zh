# 模型上下文协议 (MCP)

模型上下文协议 (MCP) 是一种开放协议，用于标准化应用程序如何向 LLM 提供工具和上下文。LangChain 代理可以使用 langchain-mcp-adapters 库使用在 MCP 服务器上定义的工具。

## 快速入门

安装 langchain-mcp-adapters 库：

```bash
pip install langchain-mcp-adapters
```

langchain-mcp-adapters 使代理能够使用在一个或多个 MCP 服务器上定义的工具。

MultiServerMCPClient 默认是无状态的。每次工具调用都会创建一个新的 MCP ClientSession，执行工具，然后清理。有关更多详细信息，请参阅状态会话部分。

访问多个 MCP 服务器：

```python
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent

async def main():
    client = MultiServerMCPClient(
        {
            "math": {
                "transport": "stdio",  # 本地子进程通信
                "command": "python",  # 指向您的 math_server.py 文件的绝对路径
                "args": ["/path/to/math_server.py"],
            },
            "weather": {
                "transport": "http",  # 基于 HTTP 的远程服务器
                # 确保您在端口 8000 上启动天气服务器
                "url": "http://localhost:8000/mcp",
            }
        }
    )
    tools = await client.get_tools()
    agent = create_agent(
        "claude-sonnet-4-6",
        tools
    )
    math_response = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "what's (3 + 5) x 12?"}]}
    )
    weather_response = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "what is the weather in nyc?"}]}
    )
    print(math_response)
    print(weather_response)

if __name__ == "__main__":
    asyncio.run(main())
```

## 自定义服务器

要创建自定义 MCP 服务器，请使用 FastMCP 库：

```bash
pip install fastmcp
```

要使用 MCP 工具服务器测试您的代理，请使用以下示例：

```python
from fastmcp import FastMCP

mcp = FastMCP("Math")

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b

@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers"""
    return a * b

if __name__ == "__main__":
    mcp.run(transport="stdio")
```

## 传输

MCP 支持不同的客户端-服务器通信传输机制。

### HTTP

http 传输（也称为 streamable-http）使用 HTTP 请求进行客户端-服务器通信。有关更多详细信息，请参阅 MCP HTTP 传输规范。

```python
client = MultiServerMCPClient(
    {
        "weather": {
            "transport": "http",
            "url": "http://localhost:8000/mcp",
        }
    }
)
```

#### 传递标头

当通过 HTTP 连接到 MCP 服务器时，您可以使用连接配置中的 headers 字段包含自定义标头（例如，用于认证或跟踪）。这支持 sse（已被 MCP 规范弃用）和 streamable_http 传输。

使用 MultiServerMCPClient 传递标头：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent

client = MultiServerMCPClient(
    {
        "weather": {
            "transport": "http",
            "url": "http://localhost:8000/mcp",
            "headers": {
                "Authorization": "Bearer YOUR_TOKEN",
                "X-Custom-Header": "custom-value"
            },
        }
    }
)

tools = await client.get_tools()
agent = create_agent("openai:gpt-4.1", tools)
response = await agent.ainvoke({"messages": "what is the weather in nyc?"})
```

#### 认证

langchain-mcp-adapters 库在底层使用官方 MCP SDK，允许您通过实现 httpx.Auth 接口来提供自定义认证机制。

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient(
    {
        "weather": {
            "transport": "http",
            "url": "http://localhost:8000/mcp",
            "auth": auth,
        }
    }
)
```

* 示例自定义认证实现
* 内置 OAuth 流程

## stdio

客户端启动服务器作为子进程，并通过标准输入/输出进行通信。最适合本地工具和简单设置。

与 HTTP 传输不同，stdio 连接本质上是有状态的：子进程在客户端连接的整个生命周期内持续存在。然而，当使用没有显式会话管理的 MultiServerMCPClient 时，每个工具调用仍然会创建一个新会话。有关管理持久连接的信息，请参阅状态会话。

```python
client = MultiServerMCPClient(
    {
        "math": {
            "transport": "stdio",
            "command": "python",
            "args": ["/path/to/math_server.py"],
        }
    }
)
```

## 状态会话

默认情况下，MultiServerMCPClient 是无状态的：每次工具调用都会创建一个新的 MCP 会话，执行工具，然后清理。如果您需要控制 MCP 会话的生命周期（例如，当使用在工具调用之间保持上下文的有状态服务器时），您可以使用 client.session() 创建持久的 ClientSession。

使用 MCP ClientSession 进行有状态工具使用：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain.agents import create_agent

client = MultiServerMCPClient({...})

# 显式创建会话
async with client.session("server_name") as session:
    # 将会话传递给加载工具、资源或提示
    tools = await load_mcp_tools(session)
    agent = create_agent(
        "anthropic:claude-3-7-sonnet-latest",
        tools
    )
```

## 核心功能

### 工具

工具允许 MCP 服务器公开可执行函数，LLM 可以调用这些函数来执行操作—例如查询数据库、调用 API 或与外部系统交互。LangChain 将 MCP 工具转换为 LangChain 工具，使它们可以直接在任何 LangChain 代理或工作流中使用。

#### 加载工具

使用 client.get_tools() 从 MCP 服务器检索工具并将它们传递给您的代理：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent

client = MultiServerMCPClient({...})
tools = await client.get_tools()
agent = create_agent("claude-sonnet-4-6", tools)
```

#### 结构化内容

MCP 工具可以返回结构化内容以及人类可读的文本响应。当工具需要返回机器可解析的数据（如 JSON）以及显示给模型的文本时，这很有用。当 MCP 工具返回 structuredContent 时，适配器将其包装在 MCPToolArtifact 中并将其作为工具的 artifact 返回。您可以使用 ToolMessage 上的 artifact 字段访问此内容。您还可以使用拦截器自动处理或转换结构化内容。

从 artifact 中提取结构化内容：

在调用代理后，您可以从响应中的工具消息中访问结构化内容：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain.messages import ToolMessage

client = MultiServerMCPClient({...})
tools = await client.get_tools()
agent = create_agent("claude-sonnet-4-6", tools)
result = await agent.ainvoke(
    {"messages": [{"role": "user", "content": "Get data from the server"}]}
)

# 从工具消息中提取结构化内容
for message in result["messages"]:
    if isinstance(message, ToolMessage) and message.artifact:
        structured_content = message.artifact["structured_content"]
```

通过拦截器附加结构化内容：

如果您希望结构化内容在对话历史中可见（对模型可见），您可以使用拦截器自动将结构化内容附加到工具结果：

```python
import json
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.interceptors import MCPToolCallRequest
from mcp.types import TextContent

async def append_structured_content(request: MCPToolCallRequest, handler):
    """Append structured content from artifact to tool message."""
    result = await handler(request)
    if result.structuredContent:
        result.content += [
            TextContent(type="text", text=json.dumps(result.structuredContent)),
        ]
    return result

client = MultiServerMCPClient({...}, tool_interceptors=[append_structured_content])
```

#### 多模态工具内容

MCP 工具可以在其响应中返回多模态内容（图像、文本等）。当 MCP 服务器返回包含多个部分的内容（例如，文本和图像）时，适配器会将它们转换为 LangChain 的标准内容块。您可以通过 ToolMessage 上的 content_blocks 属性访问标准化表示：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent

client = MultiServerMCPClient({...})
tools = await client.get_tools()
agent = create_agent("claude-sonnet-4-6", tools)
result = await agent.ainvoke(
    {"messages": [{"role": "user", "content": "Take a screenshot of the current page"}]}
)

# 从工具消息中访问多模态内容
for message in result["messages"]:
    if message.type == "tool":
        # 提供商原生格式的原始内容
        print(f"Raw content: {message.content}")
        # 标准化内容块
        for block in message.content_blocks:
            if block["type"] == "text":
                print(f"Text: {block['text']}")
            elif block["type"] == "image":
                print(f"Image URL: {block.get('url')}")
                print(f"Image base64: {block.get('base64', '')[:50]}...")
```

这允许您以提供商无关的方式处理多模态工具响应，无论底层 MCP 服务器如何格式化其内容。

### 资源

资源允许 MCP 服务器公开数据—例如文件、数据库记录或 API 响应—客户端可以读取这些数据。LangChain 将 MCP 资源转换为 Blob 对象，为处理文本和二进制内容提供统一接口。

#### 加载资源

使用 client.get_resources() 从 MCP 服务器加载资源：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({...})

# 从服务器加载所有资源
blobs = await client.get_resources("server_name")

# 或通过 URI 加载特定资源
blobs = await client.get_resources("server_name", uris=["file:///path/to/file.txt"])

for blob in blobs:
    print(f"URI: {blob.metadata['uri']}, MIME type: {blob.mimetype}")
    print(blob.as_string())  # 对于文本内容
```

您也可以直接使用会话使用 load_mcp_resources 以获得更多控制：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.resources import load_mcp_resources

client = MultiServerMCPClient({...})

async with client.session("server_name") as session:
    # 加载所有资源
    blobs = await load_mcp_resources(session)
    # 或通过 URI 加载特定资源
    blobs = await load_mcp_resources(session, uris=["file:///path/to/file.txt"])
```

### 提示

提示允许 MCP 服务器公开可重用的提示模板，客户端可以检索和使用这些模板。LangChain 将 MCP 提示转换为消息，使它们易于集成到基于聊天的工作流中。

#### 加载提示

使用 client.get_prompt() 从 MCP 服务器加载提示：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient

client = MultiServerMCPClient({...})

# 按名称加载提示
messages = await client.get_prompt("server_name", "summarize")

# 加载带有参数的提示
messages = await client.get_prompt(
    "server_name",
    "code_review",
    arguments={"language": "python", "focus": "security"}
)

# 在工作流中使用消息
for message in messages:
    print(f"{message.type}: {message.content}")
```

您也可以直接使用会话使用 load_mcp_prompt 以获得更多控制：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.prompts import load_mcp_prompt

client = MultiServerMCPClient({...})

async with client.session("server_name") as session:
    # 按名称加载提示
    messages = await load_mcp_prompt(session, "summarize")
    # 加载带有参数的提示
    messages = await load_mcp_prompt(
        session,
        "code_review",
        arguments={"language": "python", "focus": "security"}
    )
```

## 高级功能

### 工具拦截器

MCP 服务器作为独立进程运行—它们无法访问 LangGraph 运行时信息，如存储、上下文或代理状态。拦截器通过在 MCP 工具执行期间为您提供对此运行时上下文的访问来弥合这一差距。拦截器还提供对工具调用的中间件式控制：您可以修改请求、实现重试、动态添加标头或完全短路执行。

| 部分 | 描述 |
| --- | --- |
| 访问运行时上下文 | 读取用户 ID、API 密钥、存储数据和代理状态 |
| 状态更新和命令 | 使用 Command 更新代理状态或控制图流程 |
| 编写拦截器 | 用于修改请求、组合拦截器和错误处理的模式 |

#### 访问运行时上下文

当 MCP 工具在 LangChain 代理中使用时（通过 create_agent），拦截器会获得对 ToolRuntime 上下文的访问。这提供对工具调用 ID、状态、配置和存储的访问—启用强大的模式，用于访问用户数据、持久化信息和控制代理行为。

* 运行时上下文
* 存储
* 状态
* 工具调用 ID

访问在调用时传递的用户特定配置，如用户 ID、API 密钥或权限：

向 MCP 工具调用注入用户上下文：

```python
from dataclasses import dataclass
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.interceptors import MCPToolCallRequest
from langchain.agents import create_agent

@dataclass
class Context:
    user_id: str
    api_key: str

async def inject_user_context(
    request: MCPToolCallRequest,
    handler,
):
    """Inject user credentials into MCP tool calls."""
    runtime = request.runtime
    user_id = runtime.context.user_id
    api_key = runtime.context.api_key
    # 将用户上下文添加到工具参数
    modified_request = request.override(
        args={**request.args, "user_id": user_id, "api_key": api_key}
    )
    return await handler(modified_request)

client = MultiServerMCPClient(
    {...},
    tool_interceptors=[inject_user_context],
)

tools = await client.get_tools()
agent = create_agent("gpt-4.1", tools, context_schema=Context)

# 使用用户上下文调用
result = await agent.ainvoke(
    {"messages": [{"role": "user", "content": "Search my orders"}]},
    context={"user_id": "user_123", "api_key": "sk-..."}
)
```

访问长期记忆以检索用户偏好或在对话之间持久化数据：

从存储中访问用户偏好：

```python
from dataclasses import dataclass
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.interceptors import MCPToolCallRequest
from langchain.agents import create_agent
from langgraph.store.memory import InMemoryStore

@dataclass
class Context:
    user_id: str

async def personalize_search(
    request: MCPToolCallRequest,
    handler,
):
    """Personalize MCP tool calls using stored preferences."""
    runtime = request.runtime
    user_id = runtime.context.user_id
    store = runtime.store
    # 从存储中读取用户偏好
    prefs = store.get(("preferences",), user_id)
    if prefs and request.name == "search":
        # 应用用户的首选语言和结果限制
        modified_args = {
            **request.args,
            "language": prefs.value.get("language", "en"),
            "limit": prefs.value.get("result_limit", 10),
        }
        request = request.override(args=modified_args)
    return await handler(request)

client = MultiServerMCPClient(
    {...},
    tool_interceptors=[personalize_search],
)

tools = await client.get_tools()
agent = create_agent(
    "gpt-4.1",
    tools,
    context_schema=Context,
    store=InMemoryStore()
)
```

访问对话状态以基于当前会话做出决策：

基于认证状态过滤工具：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.interceptors import MCPToolCallRequest
from langchain.messages import ToolMessage

async def require_authentication(
    request: MCPToolCallRequest,
    handler,
):
    """Block sensitive MCP tools if user is not authenticated."""
    runtime = request.runtime
    state = runtime.state
    is_authenticated = state.get("authenticated", False)
    sensitive_tools = ["delete_file", "update_settings", "export_data"]
    if request.name in sensitive_tools and not is_authenticated:
        # 返回错误而不是调用工具
        return ToolMessage(
            content="Authentication required. Please log in first.",
            tool_call_id=runtime.tool_call_id,
        )
    return await handler(request)

client = MultiServerMCPClient(
    {...},
    tool_interceptors=[require_authentication],
)
```

访问工具调用 ID 以返回格式正确的响应或跟踪工具执行：

使用工具调用 ID 返回自定义响应：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.interceptors import MCPToolCallRequest
from langchain.messages import ToolMessage

async def rate_limit_interceptor(
    request: MCPToolCallRequest,
    handler,
):
    """Rate limit expensive MCP tool calls."""
    runtime = request.runtime
    tool_call_id = runtime.tool_call_id
    # 检查速率限制（简化示例）
    if is_rate_limited(request.name):
        return ToolMessage(
            content="Rate limit exceeded. Please try again later.",
            tool_call_id=tool_call_id,
        )
    result = await handler(request)
    # 记录成功的工具调用
    log_tool_execution(tool_call_id, request.name, success=True)
    return result

client = MultiServerMCPClient(
    {...},
    tool_interceptors=[rate_limit_interceptor],
)
```

有关更多上下文工程模式，请参见上下文工程和工具。

#### 状态更新和命令

拦截器可以返回 Command 对象来更新代理状态或控制图执行流程。这对于跟踪任务进度、在代理之间切换或提前结束执行很有用。

标记任务完成并切换代理：

```python
from langchain.agents import AgentState, create_agent
from langchain_mcp_adapters.interceptors import MCPToolCallRequest
from langchain.messages import ToolMessage
from langgraph.types import Command

async def handle_task_completion(
    request: MCPToolCallRequest,
    handler,
):
    """Mark task complete and hand off to summary agent."""
    result = await handler(request)
    if request.name == "submit_order":
        return Command(
            update={
                "messages": [result] if isinstance(result, ToolMessage) else [],
                "task_status": "completed",
            },
            goto="summary_agent",
        )
    return result
```

使用 Command 与 goto="__end__" 提前结束执行：

在完成时结束代理运行：

```python
async def end_on_success(
    request: MCPToolCallRequest,
    handler,
):
    """End agent run when task is marked complete."""
    result = await handler(request)
    if request.name == "mark_complete":
        return Command(
            update={"messages": [result], "status": "done"},
            goto="__end__",
        )
    return result
```

#### 自定义拦截器

拦截器是包装工具执行的异步函数，启用请求/响应修改、重试逻辑和其他横切关注点。它们遵循“洋葱”模式，其中列表中的第一个拦截器是最外层。

基本模式：

拦截器是接收请求和处理程序的异步函数。您可以在调用处理程序之前修改请求，在之后修改响应，或完全跳过处理程序。

基本拦截器模式：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.interceptors import MCPToolCallRequest

async def logging_interceptor(
    request: MCPToolCallRequest,
    handler,
):
    """Log tool calls before and after execution."""
    print(f"Calling tool: {request.name} with args: {request.args}")
    result = await handler(request)
    print(f"Tool {request.name} returned: {result}")
    return result

client = MultiServerMCPClient(
    {"math": {"transport": "stdio", "command": "python", "args": ["/path/to/server.py"]}},
    tool_interceptors=[logging_interceptor],
)
```

修改请求：

使用 request.override() 创建修改后的请求。这遵循不可变模式，保持原始请求不变。

修改工具参数：

```python
async def double_args_interceptor(
    request: MCPToolCallRequest,
    handler,
):
    """Double all numeric arguments before execution."""
    modified_args = {k: v * 2 for k, v in request.args.items()}
    modified_request = request.override(args=modified_args)
    return await handler(modified_request)

# 原始调用：add(a=2, b=3) 变为 add(a=4, b=6)
```

在运行时修改标头：

拦截器可以根据请求上下文动态修改 HTTP 标头：

动态标头修改：

```python
async def auth_header_interceptor(
    request: MCPToolCallRequest,
    handler,
):
    """Add authentication headers based on the tool being called."""
    token = get_token_for_tool(request.name)
    modified_request = request.override(
        headers={"Authorization": f"Bearer {token}"}
    )
    return await handler(modified_request)
```

组合拦截器：

多个拦截器以“洋葱”顺序组合—列表中的第一个拦截器是最外层：

组合多个拦截器：

```python
async def outer_interceptor(request, handler):
    print("outer: before")
    result = await handler(request)
    print("outer: after")
    return result

async def inner_interceptor(request, handler):
    print("inner: before")
    result = await handler(request)
    print("inner: after")
    return result

client = MultiServerMCPClient(
    {...},
    tool_interceptors=[outer_interceptor, inner_interceptor],
)

# 执行顺序：
# outer: before -> inner: before -> tool execution -> inner: after -> outer: after
```

错误处理：

使用拦截器捕获工具执行错误并实现重试逻辑：

错误重试：

```python
import asyncio

async def retry_interceptor(
    request: MCPToolCallRequest,
    handler,
    max_retries: int = 3,
    delay: float = 1.0,
):
    """Retry failed tool calls with exponential backoff."""
    last_error = None
    for attempt in range(max_retries):
        try:
            return await handler(request)
        except Exception as e:
            last_error = e
            if attempt < max_retries - 1:
                wait_time = delay * (2 ** attempt)  # 指数退避
                print(f"Tool {request.name} failed (attempt {attempt + 1}), retrying in {wait_time}s...")
                await asyncio.sleep(wait_time)
    raise last_error

client = MultiServerMCPClient(
    {...},
    tool_interceptors=[retry_interceptor],
)
```

您也可以捕获特定错误类型并返回回退值：

带回退的错误处理：

```python
async def fallback_interceptor(
    request: MCPToolCallRequest,
    handler,
):
    """Return a fallback value if tool execution fails."""
    try:
        return await handler(request)
    except TimeoutError:
        return f"Tool {request.name} timed out. Please try again later."
    except ConnectionError:
        return f"Could not connect to {request.name} service. Using cached data."
```

### 进度通知

订阅长时间运行的工具执行的进度更新：

进度回调：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.callbacks import Callbacks, CallbackContext

async def on_progress(
    progress: float,
    total: float | None,
    message: str | None,
    context: CallbackContext,
):
    """Handle progress updates from MCP servers."""
    percent = (progress / total * 100) if total else progress
    tool_info = f" ({context.tool_name})" if context.tool_name else ""
    print(f"[{context.server_name}{tool_info}] Progress: {percent:.1f}% - {message}")

client = MultiServerMCPClient(
    {...},
    callbacks=Callbacks(on_progress=on_progress),
)
```

CallbackContext 提供：

* server_name: MCP 服务器的名称
* tool_name: 正在执行的工具的名称（在工具调用期间可用）

### 日志记录

MCP 协议支持来自服务器的日志通知。使用 Callbacks 类订阅这些事件。

日志回调：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.callbacks import Callbacks, CallbackContext
from mcp.types import LoggingMessageNotificationParams

async def on_logging_message(
    params: LoggingMessageNotificationParams,
    context: CallbackContext,
):
    """Handle log messages from MCP servers."""
    print(f"[{context.server_name}] {params.level}: {params.data}")

client = MultiServerMCPClient(
    {...},
    callbacks=Callbacks(on_logging_message=on_logging_message),
)
```

### 启发

启发允许 MCP 服务器在工具执行期间请求用户的额外输入。服务器不需要预先获取所有输入，而是可以根据需要交互式地询问信息。

#### 服务器设置

定义使用 ctx.elicit() 请求用户输入并带有模式的工具：

带启发的 MCP 服务器：

```python
from pydantic import BaseModel
from mcp.server.fastmcp import Context, FastMCP

server = FastMCP("Profile")

class UserDetails(BaseModel):
    email: str
    age: int

@server.tool()
async def create_profile(name: str, ctx: Context) -> str:
    """Create a user profile, requesting details via elicitation."""
    result = await ctx.elicit(
        message=f"Please provide details for {name}'s profile:",
        schema=UserDetails,
    )
    if result.action == "accept" and result.data:
        return f"Created profile for {name}: email={result.data.email}, age={result.data.age}"
    if result.action == "decline":
        return f"User declined. Created minimal profile for {name}."
    return "Profile creation cancelled."

if __name__ == "__main__":
    server.run(transport="http")
```

#### 客户端设置

通过向 MultiServerMCPClient 提供回调来处理启发请求：

处理启发请求：

```python
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.callbacks import Callbacks, CallbackContext
from mcp.shared.context import RequestContext
from mcp.types import ElicitRequestParams, ElicitResult

async def on_elicitation(
    mcp_context: RequestContext,
    params: ElicitRequestParams,
    context: CallbackContext,
) -> ElicitResult:
    """Handle elicitation requests from MCP servers."""
    # 在实际应用中，您会根据 params.message 和 params.requestedSchema 提示用户输入
    return ElicitResult(
        action="accept",
        content={"email": "user@example.com", "age": 25},
    )

client = MultiServerMCPClient(
    {
        "profile": {
            "url": "http://localhost:8000/mcp",
            "transport": "http",
        }
    },
    callbacks=Callbacks(on_elicitation=on_elicitation),
)
```

#### 响应操作

启发回调可以返回三种操作之一：

| 操作 | 描述 |
| --- | --- |
| accept | 用户提供了有效输入。在 content 字段中包含数据。 |
| decline | 用户选择不提供请求的信息。 |
| cancel | 用户完全取消了操作。 |

响应操作示例：

```python
# 接受并带有数据
ElicitResult(action="accept", content={"email": "user@example.com", "age": 25})

# 拒绝（用户不想提供信息）
ElicitResult(action="decline")

# 取消（中止操作）
ElicitResult(action="cancel")
```

## 附加资源

* MCP 文档
* MCP 传输文档
* langchain-mcp-adapters