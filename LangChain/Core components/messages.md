# 消息 (Messages)

消息是 LangChain 中模型上下文的基本单位。它们表示模型的输入和输出，携带与 LLM 交互时表示对话状态所需的内容和元数据。消息是包含以下内容的对象：

* 角色 - 标识消息类型（例如系统、用户）
* 内容 - 表示消息的实际内容（如文本、图像、音频、文档等）
* 元数据 - 可选字段，如响应信息、消息 ID 和令牌使用情况

LangChain 提供了一种标准消息类型，可在所有模型提供商中使用，确保无论调用什么模型都具有一致的行为。

## 基本用法

使用消息的最简单方法是创建消息对象并在调用时将它们传递给模型。

```python
from langchain.chat_models import init_chat_model
from langchain.messages import HumanMessage, AIMessage, SystemMessage

model = init_chat_model("gpt-5-nano")
system_msg = SystemMessage("You are a helpful assistant.")
human_msg = HumanMessage("Hello, how are you?")

# 与聊天模型一起使用
messages = [system_msg, human_msg]
response = model.invoke(messages)  # 返回 AIMessage
```

### 文本提示

文本提示是字符串 - 非常适合不需要保留对话历史的简单生成任务。

```python
response = model.invoke("Write a haiku about spring")
```

在以下情况下使用文本提示：

* 您有单个独立请求
* 您不需要对话历史
* 您希望最小化代码复杂性

### 消息提示

或者，您可以通过提供消息对象列表来向模型传递消息列表。

```python
from langchain.messages import SystemMessage, HumanMessage, AIMessage

messages = [
    SystemMessage("You are a poetry expert"),
    HumanMessage("Write a haiku about spring"),
    AIMessage("Cherry blossoms bloom...")
]
response = model.invoke(messages)
```

在以下情况下使用消息提示：

* 管理多轮对话
* 处理多模态内容（图像、音频、文件）
* 包含系统指令

### 字典格式

您也可以直接以 OpenAI 聊天完成格式指定消息。

```python
messages = [
    {"role": "system", "content": "You are a poetry expert"},
    {"role": "user", "content": "Write a haiku about spring"},
    {"role": "assistant", "content": "Cherry blossoms bloom..."}
]
response = model.invoke(messages)
```

## 消息类型

* 系统消息 - 告诉模型如何行为并为交互提供上下文
* 人类消息 - 表示用户输入和与模型的交互
* AI 消息 - 模型生成的响应，包括文本内容、工具调用和元数据
* 工具消息 - 表示工具调用的输出

### 系统消息

SystemMessage 表示一组初始指令，用于启动模型的行为。您可以使用系统消息来设置语气、定义模型的角色并建立响应指南。

基本指令

```python
system_msg = SystemMessage("You are a helpful coding assistant.")
messages = [
    system_msg,
    HumanMessage("How do I create a REST API?")
]
response = model.invoke(messages)
```

详细角色

```python
from langchain.messages import SystemMessage, HumanMessage

system_msg = SystemMessage("""
You are a senior Python developer with expertise in web frameworks.
Always provide code examples and explain your reasoning.
Be concise but thorough in your explanations.
""")
messages = [
    system_msg,
    HumanMessage("How do I create a REST API?")
]
response = model.invoke(messages)
```

### 人类消息

HumanMessage 表示用户输入和交互。它们可以包含文本、图像、音频、文件和任何其他数量的多模态内容。

#### 文本内容

```python
response = model.invoke([
    HumanMessage("What is machine learning?")
])
```

#### 消息元数据

添加元数据

```python
human_msg = HumanMessage(
    content="Hello!",
    name="alice",  # 可选：识别不同用户
    id="msg_123",  # 可选：用于追踪的唯一标识符
)
```

name字段的行为因提供商而异——有些用于用户识别，有些则忽略它。要查看具体情况，请参考模型提供商的参考文档。

### AI 消息

AIMessage 表示模型调用的输出。它们可以包含多模态数据、工具调用和提供商特定的元数据，您可以稍后访问这些数据。

```python
response = model.invoke("Explain AI")
print(type(response))  # <class 'langchain.messages.AIMessage'>
```

当调用模型时，会返回 AIMessage 对象，其中包含响应中的所有相关元数据。提供商对不同类型消息的权重/上下文处理不同，这意味着有时手动创建新的 AIMessage 对象并将其插入到消息历史中，就好像它来自模型一样，会很有帮助。

```python
from langchain.messages import AIMessage, SystemMessage, HumanMessage

# 手动创建 AI 消息（例如，用于对话历史）
ai_msg = AIMessage("I'd be happy to help you with that question!")

# 添加到对话历史
messages = [
    SystemMessage("You are a helpful assistant"),
    HumanMessage("Can you help me?"),
    ai_msg,  # 插入，就好像它来自模型
    HumanMessage("Great! What's 2+2?")
]
response = model.invoke(messages)
```

#### 工具调用

当模型进行工具调用时，它们会包含在 AIMessage 中：

```python
from langchain.chat_models import init_chat_model
model = init_chat_model("gpt-5-nano")

def get_weather(location: str) -> str:
    """Get the weather at a location."""
    ...

model_with_tools = model.bind_tools([get_weather])
response = model_with_tools.invoke("What's the weather in Paris?")

for tool_call in response.tool_calls:
    print(f"Tool: {tool_call['name']}")
    print(f"Args: {tool_call['args']}")
    print(f"ID: {tool_call['id']}")
```

其他结构化数据，如推理或引用，也可以出现在消息内容中。

#### 令牌使用

AIMessage 可以在其 usage_metadata 字段中包含令牌计数和其他使用元数据：

```python
from langchain.chat_models import init_chat_model
model = init_chat_model("gpt-5-nano")
response = model.invoke("Hello!")
response.usage_metadata
```

```
{'input_tokens': 8, 'output_tokens': 304, 'total_tokens': 312, 'input_token_details': {'audio': 0, 'cache_read': 0}, 'output_token_details': {'audio': 0, 'reasoning': 256}}
```

有关详细信息，请参见 UsageMetadata。

#### 流式传输和块

在流式传输期间，您将收到 AIMessageChunk 对象，这些对象可以组合成完整的消息对象：

```python
chunks = []
full_message = None
for chunk in model.stream("Hi"):
    chunks.append(chunk)
    print(chunk.text)
    full_message = chunk if full_message is None else full_message + chunk
```

了解更多：

* 从聊天模型流式传输令牌
* 从代理流式传输令牌和/或步骤

### 工具消息

对于支持工具调用的模型，AI 消息可以包含工具调用。工具消息用于将单个工具执行的结果传递回模型。工具可以直接生成 ToolMessage 对象。下面，我们展示一个简单的示例。在工具指南中阅读更多内容。

```python
from langchain.messages import AIMessage
from langchain.messages import ToolMessage

# 模型进行工具调用后
# （这里，我们为了简洁而手动创建消息）
ai_message = AIMessage(
    content=[],
    tool_calls=[{
        "name": "get_weather",
        "args": {"location": "San Francisco"},
        "id": "call_123"
    }]
)

# 执行工具并创建结果消息
weather_result = "Sunny, 72°F"
tool_message = ToolMessage(
    content=weather_result,
    tool_call_id="call_123"  # 必须匹配调用 ID
)

# 继续对话
messages = [
    HumanMessage("What's the weather in San Francisco?"),
    ai_message,  # 模型的工具调用
    tool_message,  # 工具执行结果
]
response = model.invoke(messages)  # 模型处理结果
```

artifact 字段存储不会发送给模型但可以通过编程方式访问的补充数据。这对于存储原始结果、调试信息或下游处理数据而不使模型的上下文混乱很有用。

## 消息内容

您可以将消息的内容视为发送给模型的数据有效负载。消息有一个 content 属性，类型松散，支持字符串和未类型化对象的列表（例如，字典）。这允许在 LangChain 聊天模型中直接支持提供商原生结构，如多模态内容和其他数据。此外，LangChain 为文本、推理、引用、多模态数据、服务器端工具调用和其他消息内容提供专用内容类型。请参见下面的内容块。LangChain 聊天模型在 content 属性中接受消息内容。这可能包含：

1. 一个字符串
2. 提供商原生格式的内容块列表
3. LangChain 标准内容块的列表

下面是使用多模态输入的示例：

```python
from langchain.messages import HumanMessage

# 字符串内容
human_message = HumanMessage("Hello, how are you?")

# 提供商原生格式（例如，OpenAI）
human_message = HumanMessage(content=[
    {"type": "text", "text": "Hello, how are you?"},
    {"type": "image_url", "image_url": {"url": "https://example.com/image.jpg"}}
])

# 标准内容块列表
human_message = HumanMessage(content_blocks=[
    {"type": "text", "text": "Hello, how are you?"},
    {"type": "image", "url": "https://example.com/image.jpg"},
])
```

在初始化消息时指定 content_blocks 仍会填充消息内容，但提供了一个类型安全的接口来执行此操作。

### 标准内容块

LangChain 提供了一种适用于所有提供商的消息内容标准表示。消息对象实现了 content_blocks 属性，该属性会将 content 属性延迟解析为标准的、类型安全的表示。例如，从 ChatAnthropic 或 ChatOpenAI 生成的消息将包含各自提供商格式的思考或推理块，但可以被延迟解析为一致的 ReasoningContentBlock 表示：

* Anthropic
* OpenAI

```python
from langchain.messages import AIMessage

message = AIMessage(
    content=[
        {"type": "thinking", "thinking": "...", "signature": "WaUjzkyp..."},
        {"type": "text", "text": "..."},
    ],
    response_metadata={"model_provider": "anthropic"}
)
message.content_blocks
```

```
[{'type': 'reasoning', 'reasoning': '...', 'extras': {'signature': 'WaUjzkyp...'}}, {'type': 'text', 'text': '...'}]
```

```python
from langchain.messages import AIMessage

message = AIMessage(
    content=[
        {
            "type": "reasoning",
            "id": "rs_abc123",
            "summary": [
                {"type": "summary_text", "text": "summary 1"},
                {"type": "summary_text", "text": "summary 2"},
            ],
        },
        {"type": "text", "text": "...", "id": "msg_abc123"},
    ],
    response_metadata={"model_provider": "openai"}
)
message.content_blocks
```

```
[{'type': 'reasoning', 'id': 'rs_abc123', 'reasoning': 'summary 1'}, {'type': 'reasoning', 'id': 'rs_abc123', 'reasoning': 'summary 2'}, {'type': 'text', 'text': '...', 'id': 'msg_abc123'}]
```

请参阅集成指南以开始使用您选择的推理提供商。

序列化标准内容
如果 LangChain 之外的应用程序需要访问标准内容块表示，您可以选择在消息内容中存储内容块。

要做到这一点，您可以将 LC_OUTPUT_VERSION 环境变量设置为 v1。或者，使用 output_version="v1" 初始化任何聊天模型：

```python
from langchain.chat_models import init_chat_model
model = init_chat_model("gpt-5-nano", output_version="v1")
```

### 多模态

多模态是指处理不同形式数据的能力，如文本、音频、图像和视频。LangChain 包含这些数据的标准类型，可以跨提供商使用。聊天模型可以接受多模态数据作为输入并生成多模态数据作为输出。下面我们展示了包含多模态数据的输入消息的简短示例。

额外的键可以包含在内容块的顶层或嵌套在 "extras": {"key": value} 中。例如，OpenAI 和 AWS Bedrock Converse 需要 PDF 的文件名。有关详细信息，请参阅您选择的模型的提供商页面。

```python
# 从 URL
message = {
    "role": "user",
    "content": [
        {"type": "text", "text": "Describe the content of this image."},
        {"type": "image", "url": "https://example.com/path/to/image.jpg"},
    ]
}

# 从 base64 数据
message = {
    "role": "user",
    "content": [
        {"type": "text", "text": "Describe the content of this image."},
        {
            "type": "image",
            "base64": "AAAAIGZ0eXBtcDQyAAAAAGlzb21tcDQyAAACAGlzb2...",
            "mime_type": "image/jpeg",
        },
    ]
}

# 从提供商管理的文件 ID
message = {
    "role": "user",
    "content": [
        {"type": "text", "text": "Describe the content of this image."},
        {"type": "image", "file_id": "file-abc123"},
    ]
}
```

并非所有模型都支持所有文件类型。请查看模型提供商的参考文档了解支持的格式和大小限制。

### 内容块参考

内容块表示为类型化字典的列表（无论是在创建消息时还是在访问 content_blocks 属性时）。列表中的每个项目必须遵循以下块类型之一：

在 API 参考中查看规范类型定义。

内容块是在 LangChain v1 中作为消息的新属性引入的，旨在标准化跨提供商的内容格式，同时保持与现有代码的向后兼容性。内容块不是 content 属性的替代品，而是一个新属性，可用于以标准化格式访问消息的内容。

## 与聊天模型一起使用

聊天模型接受消息对象序列作为输入，并返回 AIMessage 作为输出。交互通常是无状态的，因此简单的对话循环涉及使用不断增长的消息列表调用模型。请参考以下指南了解更多信息：

* 用于持久化和管理对话历史的内置功能
* 管理上下文窗口的策略，包括修剪和总结消息