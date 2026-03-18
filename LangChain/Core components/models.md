# 模型 (Models)

LLM 是强大的 AI 工具，可以像人类一样解释和生成文本。它们足够通用，可以编写内容、翻译语言、总结和回答问题，而不需要为每个任务进行专门的训练。除了文本生成外，许多模型还支持：

* 工具调用 - 调用外部工具（如数据库查询或 API 调用）并在响应中使用结果。
* 结构化输出 - 模型的响应被约束为遵循定义的格式。
* 多模态 - 处理和返回文本以外的数据，如图像、音频和视频。
* 推理 - 模型执行多步推理以得出结论。

模型是代理的推理引擎。它们驱动代理的决策过程，决定调用哪些工具，如何解释结果，以及何时提供最终答案。您选择的模型的质量和能力直接影响代理的基线可靠性和性能。不同的模型在不同任务上表现出色 - 有些更擅长遵循复杂的指令，有些更擅长结构化推理，有些支持更大的上下文窗口来处理更多信息。LangChain 的标准模型接口使您能够访问许多不同的提供商集成，这使得实验和在模型之间切换以找到最适合您用例的模型变得容易。

有关提供商特定的集成信息和功能，请参阅提供商的聊天模型页面。

## 基本用法

模型可以通过两种方式使用：

1. 与代理一起 - 创建代理时可以动态指定模型。
2. 独立使用 - 模型可以直接调用（在代理循环之外）进行文本生成、分类或提取等任务，而不需要代理框架。

相同的模型接口在两种上下文中都有效，这使您可以灵活地从简单开始，并根据需要扩展到更复杂的基于代理的工作流程。

### 初始化模型

在 LangChain 中开始使用独立模型的最简单方法是使用 `init_chat_model` 从您选择的聊天模型提供商初始化一个（下面的示例）：

* OpenAI
* Anthropic
* Azure
* Google Gemini
* AWS Bedrock
* HuggingFace

👉 阅读 OpenAI 聊天模型集成文档

```bash
pip install -U "langchain[openai]"
```

```python
import os
from langchain.chat_models import init_chat_model

os.environ["OPENAI_API_KEY"] = "sk-..."
model = init_chat_model("gpt-5.2")
```

👉 阅读 Anthropic 聊天模型集成文档

```bash
pip install -U "langchain[anthropic]"
```

```python
import os
from langchain.chat_models import init_chat_model

os.environ["ANTHROPIC_API_KEY"] = "sk-..."
model = init_chat_model("claude-sonnet-4-6")
```

👉 阅读 Azure 聊天模型集成文档

```bash
pip install -U "langchain[openai]"
```

```python
import os
from langchain.chat_models import init_chat_model

os.environ["AZURE_OPENAI_API_KEY"] = "..."
os.environ["AZURE_OPENAI_ENDPOINT"] = "..."
os.environ["OPENAI_API_VERSION"] = "2025-03-01-preview"

model = init_chat_model(
    "azure_openai:gpt-5.2",
    azure_deployment=os.environ["AZURE_OPENAI_DEPLOYMENT_NAME"],
)
```

👉 阅读 Google GenAI 聊天模型集成文档

```bash
pip install -U "langchain[google-genai]"
```

```python
import os
from langchain.chat_models import init_chat_model

os.environ["GOOGLE_API_KEY"] = "..."
model = init_chat_model("google_genai:gemini-2.5-flash-lite")
```

👉 阅读 AWS Bedrock 聊天模型集成文档

```bash
pip install -U "langchain[aws]"
```

```python
from langchain.chat_models import init_chat_model

# 按照这里的步骤配置您的凭证：
# https://docs.aws.amazon.com/bedrock/latest/userguide/getting-started.html
model = init_chat_model(
    "anthropic.claude-3-5-sonnet-20240620-v1:0",
    model_provider="bedrock_converse",
)
```

👉 阅读 HuggingFace 聊天模型集成文档

```bash
pip install -U "langchain[huggingface]"
```

```python
import os
from langchain.chat_models import init_chat_model

os.environ["HUGGINGFACEHUB_API_TOKEN"] = "hf_..."
model = init_chat_model(
    "microsoft/Phi-3-mini-4k-instruct",
    model_provider="huggingface",
    temperature=0.7,
    max_tokens=1024,
)
```

```python
response = model.invoke("Why do parrots talk?")
```

有关更多详细信息，包括如何传递模型参数，请参阅 `init_chat_model`。

### 支持的模型

LangChain 支持所有主要的模型提供商，包括 OpenAI、Anthropic、Google、Azure、AWS Bedrock 等。每个提供商都提供各种具有不同功能的模型。有关 LangChain 中支持的模型的完整列表，请参阅集成页面。

### 关键方法

## 调用 (Invoke)

模型将消息作为输入，并在生成完整响应后输出消息。

## 流式传输 (Stream)

调用模型，但实时流式传输生成的输出。

## 批处理 (Batch)

批量向模型发送多个请求以进行更高效的处理。

除了聊天模型外，LangChain 还提供对其他相邻技术的支持，如嵌入模型和向量存储。有关详细信息，请参阅集成页面。

## 参数

聊天模型接受可用于配置其行为的参数。支持的参数的完整集合因模型和提供商而异，但标准参数包括：

model

string

required

您要与提供商一起使用的特定模型的名称或标识符。您还可以使用 ':' 格式在单个参数中指定模型及其提供商，例如 'openai:o1'。

api_key

string

与模型提供商进行身份验证所需的密钥。这通常是在您注册访问模型时颁发的。通常通过设置环境变量来访问。

temperature

number

控制模型输出的随机性。数字越高，响应越有创意；数字越低，响应越确定。

max_tokens

number

限制响应中的总令牌数，有效地控制输出的长度。

timeout

number

在取消请求之前等待模型响应的最长时间（以秒为单位）。

max_retries

number

default:"6"

如果请求因网络超时或速率限制等问题而失败，系统将尝试重新发送请求的最大次数。重试使用带有抖动的指数退避。网络错误、速率限制 (429) 和服务器错误 (5xx) 会自动重试。客户端错误如 401（未授权）或 404 不会重试。对于在不可靠网络上运行的长时间代理任务，考虑将其增加到 10-15。

使用 `init_chat_model`，将这些参数作为内联关键字参数传递：

使用模型参数初始化

```python
model = init_chat_model(
    "claude-sonnet-4-6",
    # 传递给模型的关键字参数：
    temperature=0.7,
    timeout=30,
    max_tokens=1000,
    max_retries=6,  # 默认值；对于不可靠的网络增加
)
```

每个聊天模型集成可能有额外的参数用于控制提供商特定的功能。例如，ChatOpenAI 有 `use_responses_api` 来指示是否使用 OpenAI Responses 或 Completions API。要查找给定聊天模型支持的所有参数，请前往聊天模型集成页面。

## 调用

必须调用聊天模型才能生成输出。有三种主要的调用方法，每种方法适用于不同的用例。

### 调用 (Invoke)

调用模型的最直接方法是使用 `invoke()` 处理单个消息或消息列表。

单个消息

```python
response = model.invoke("Why do parrots have colorful feathers?")
print(response)
```

可以向聊天模型提供消息列表来表示对话历史。每条消息都有一个角色，模型用它来指示谁在对话中发送了消息。有关角色、类型和内容的更多详细信息，请参阅消息指南。

字典格式

```python
conversation = [
    {"role": "system", "content": "You are a helpful assistant that translates English to French."},
    {"role": "user", "content": "Translate: I love programming."},
    {"role": "assistant", "content": "J'adore la programmation."},
    {"role": "user", "content": "Translate: I love building applications."}
]
response = model.invoke(conversation)
print(response)  # AIMessage("J'adore créer des applications.")
```

消息对象

```python
from langchain.messages import HumanMessage, AIMessage, SystemMessage

conversation = [
    SystemMessage("You are a helpful assistant that translates English to French."),
    HumanMessage("Translate: I love programming."),
    AIMessage("J'adore la programmation."),
    HumanMessage("Translate: I love building applications.")
]
response = model.invoke(conversation)
print(response)  # AIMessage("J'adore créer des applications.")
```

如果您的调用的返回类型是字符串，请确保您使用的是聊天模型而不是 LLM。传统的文本完成 LLM 直接返回字符串。LangChain 聊天模型以 "Chat" 为前缀，例如 ChatOpenAI(/oss/integrations/chat/openai)。

### 流式传输 (Stream)

大多数模型可以在生成输出内容时流式传输。通过逐步显示输出，流式传输显著改善了用户体验，特别是对于较长的响应。调用 `stream()` 返回一个生成器，在生成输出块时产生它们。您可以使用循环实时处理每个块：

```python
for chunk in model.stream("Why do parrots have colorful feathers?"):
    print(chunk.text, end="|", flush=True)
```

与 `invoke()` 在模型完成生成完整响应后返回单个 AIMessage 不同，`stream()` 返回多个 AIMessageChunk 对象，每个对象包含输出文本的一部分。重要的是，流中的每个块都设计为通过求和聚合成完整消息：

构建 AIMessage

```python
full = None  # None | AIMessageChunk
for chunk in model.stream("What color is the sky?"):
    full = chunk if full is None else full + chunk
    print(full.text)  # The
                      # The sky
                      # The sky is
                      # The sky is typically
                      # The sky is typically blue
                      # ...
print(full.content_blocks)  # [{"type": "text", "text": "The sky is typically blue..."}]
```

生成的消息可以像使用 `invoke()` 生成的消息一样处理 - 例如，它可以聚合到消息历史中，并作为对话上下文传递回模型。

流式传输只有在程序中的所有步骤都知道如何处理块流时才有效。例如，一个不支持流式传输的应用程序是需要在处理之前将整个输出存储在内存中的应用程序。

### 批处理 (Batch)

批量处理模型的一组独立请求可以显著提高性能并降低成本，因为处理可以并行进行：

批处理

```python
responses = model.batch([
    "Why do parrots have colorful feathers?",
    "How do airplanes fly?",
    "What is quantum computing?"
])
for response in responses:
    print(response)
```

本节描述了聊天模型方法 `batch()`，它在客户端并行化模型调用。它与推理提供商支持的批处理 API（如 OpenAI 或 Anthropic）不同。

默认情况下，`batch()` 只会返回整个批处理的最终输出。如果您希望在每个输入完成生成时接收其输出，您可以使用 `batch_as_completed()` 流式传输结果：

完成时产生批处理响应

```python
for response in model.batch_as_completed([
    "Why do parrots have colorful feathers?",
    "How do airplanes fly?",
    "What is quantum computing?"
]):
    print(response)
```

使用 `batch_as_completed()` 时，结果可能会乱序到达。每个结果都包括输入索引，用于匹配以根据需要重建原始顺序。

使用 `batch()` 或 `batch_as_completed()` 处理大量输入时，您可能希望控制最大并行调用数。这可以通过在 RunnableConfig 字典中设置 `max_concurrency` 属性来完成。

带有最大并发的批处理

```python
model.batch(
    list_of_inputs,
    config={
        'max_concurrency': 5,  # 限制为 5 个并行调用
    }
)
```

有关支持的属性的完整列表，请参阅 RunnableConfig 参考。

有关批处理的更多详细信息，请参阅参考。

## 工具调用

模型可以请求调用执行从数据库获取数据、搜索网络或运行代码等任务的工具。工具是以下内容的配对：

1. 模式，包括工具的名称、描述和/或参数定义（通常是 JSON 模式）
2. 要执行的函数或可运行对象。

您可能会听到术语"函数调用"。我们将其与"工具调用"互换使用。

以下是用户和模型之间的基本工具调用流程：要使您定义的工具可供模型使用，您必须使用 `bind_tools` 绑定它们。在后续调用中，模型可以根据需要选择调用任何绑定的工具。一些模型提供商提供可以通过模型或调用参数启用的工具调用功能（例如 ChatOpenAI、ChatAnthropic）。有关详细信息，请查看各自的提供商参考。

有关创建工具的详细信息和其他选项，请参阅工具指南。

绑定用户工具

```python
from langchain.tools import tool

@tool
def get_weather(location: str) -> str:
    """Get the weather at a location."""
    return f"It's sunny in {location}."

model_with_tools = model.bind_tools([get_weather])
response = model_with_tools.invoke("What's the weather like in Boston?")

for tool_call in response.tool_calls:
    # 查看模型进行的工具调用
    print(f"Tool: {tool_call['name']}")
    print(f"Args: {tool_call['args']}")
```

绑定用户定义的工具时，模型的响应包括执行工具的请求。当单独使用模型而不是代理时，由您负责执行请求的工具并将结果返回给模型以供后续推理使用。当使用代理时，代理循环将处理工具执行循环。

## 结构化输出

模型可以被请求以匹配给定模式的格式提供响应。这对于确保输出可以轻松解析并用于后续处理很有用。LangChain 支持多种模式类型和强制执行结构化输出的方法。

要了解结构化输出，请参阅结构化输出。

* Pydantic
* TypedDict
* JSON Schema

Pydantic 模型提供了最丰富的功能集，包括字段验证、描述和嵌套结构。

```python
from pydantic import BaseModel, Field

class Movie(BaseModel):
    """A movie with details."""
    title: str = Field(description="The title of the movie")
    year: int = Field(description="The year the movie was released")
    director: str = Field(description="The director of the movie")
    rating: float = Field(description="The movie's rating out of 10")

model_with_structure = model.with_structured_output(Movie)
response = model_with_structure.invoke("Provide details about the movie Inception")
print(response)  # Movie(title="Inception", year=2010, director="Christopher Nolan", rating=8.8)
```

Python 的 TypedDict 提供了 Pydantic 模型的简单替代方案，非常适合不需要运行时验证的情况。

```python
from typing_extensions import TypedDict, Annotated

class MovieDict(TypedDict):
    """A movie with details."""
    title: Annotated[str, ..., "The title of the movie"]
    year: Annotated[int, ..., "The year the movie was released"]
    director: Annotated[str, ..., "The director of the movie"]
    rating: Annotated[float, ..., "The movie's rating out of 10"]

model_with_structure = model.with_structured_output(MovieDict)
response = model_with_structure.invoke("Provide details about the movie Inception")
print(response)  # {'title': 'Inception', 'year': 2010, 'director': 'Christopher Nolan', 'rating': 8.8}
```

提供 JSON Schema 以获得最大的控制和互操作性。

```python
import json

json_schema = {
    "title": "Movie",
    "description": "A movie with details",
    "type": "object",
    "properties": {
        "title": {
            "type": "string",
            "description": "The title of the movie"
        },
        "year": {
            "type": "integer",
            "description": "The year the movie was released"
        },
        "director": {
            "type": "string",
            "description": "The director of the movie"
        },
        "rating": {
            "type": "number",
            "description": "The movie's rating out of 10"
        }
    },
    "required": ["title", "year", "director", "rating"]
}

model_with_structure = model.with_structured_output(
    json_schema,
    method="json_schema",
)
response = model_with_structure.invoke("Provide details about the movie Inception")
print(response)  # {'title': 'Inception', 'year': 2010, ...}
```

结构化输出的关键考虑因素

* 方法参数：一些提供商支持不同的结构化输出方法：

  + 'json_schema'：使用提供商提供的专用结构化输出功能。
  + 'function_calling'：通过强制遵循给定模式的工具调用来派生结构化输出。
  + 'json_mode'：一些提供商提供的 'json_schema' 的前身。生成有效的 JSON，但模式必须在提示中描述。
* 包含原始：设置 include_raw=True 以获取解析的输出和原始 AI 消息。
* 验证：Pydantic 模型提供自动验证。TypedDict 和 JSON Schema 需要手动验证。

请参阅提供商的集成页面了解支持的方法和配置选项。

## 高级主题

### 模型配置文件

模型配置文件需要 langchain>=1.1。

LangChain 聊天模型可以通过 .profile 属性公开支持的功能和能力的字典：

```python
model.profile
# {
# "max_input_tokens": 400000,
# "image_inputs": True,
# "reasoning_output": True,
# "tool_calling": True,
# ...
# }
```

请参考 API 参考中的完整字段集。模型配置文件数据的大部分由 models.dev 项目提供，这是一个提供模型能力数据的开源计划。这些数据会被额外的字段增强，以用于 LangChain。这些增强会随着上游项目的发展而保持一致。模型配置文件数据允许应用程序动态地适应模型能力。例如：

1. 摘要中间件可以基于模型的上下文窗口大小触发摘要。
2. create_agent 中的结构化输出策略可以自动推断（例如，通过检查对原生结构化输出功能的支持）。
3. 模型输入可以基于支持的模态和最大输入令牌进行限制。

模型配置文件是测试版功能。配置文件的格式可能会更改。

### 多模态

某些模型可以处理和返回非文本数据，如图像、音频和视频。您可以通过提供内容块将非文本数据传递给模型。

所有具有底层多模态能力的 LangChain 聊天模型都支持：

1. 跨提供商标准格式的数据（请参阅我们的消息指南）
2. OpenAI 聊天完成格式
3. 特定于该提供商的原生格式（例如，Anthropic 模型接受 Anthropic 原生格式）

有关详细信息，请参阅消息指南的多模态部分。模型可以在其响应中返回多模态数据。如果被调用这样做，生成的 AIMessage 将具有带有多模态类型的内容块。

多模态输出

```python
response = model.invoke("Create a picture of a cat")
print(response.content_blocks)
# [
# {"type": "text", "text": "Here's a picture of a cat"},
# {"type": "image", "base64": "...", "mime_type": "image/jpeg"},
# ]
```

有关特定提供商的详细信息，请参阅集成页面。

### 推理

许多模型能够执行多步推理以得出结论。这涉及将复杂问题分解为更小、更易于管理的步骤。如果底层模型支持，您可以展示这个推理过程，以更好地理解模型如何得出最终答案。

```python
for chunk in model.stream("Why do parrots have colorful feathers?"):
    reasoning_steps = [r for r in chunk.content_blocks if r["type"] == "reasoning"]
    print(reasoning_steps if reasoning_steps else chunk.text)
```

根据模型的不同，您有时可以指定它应该投入到推理中的努力程度。同样，您可以请求模型完全关闭推理。这可能采取推理的分类“层级”形式（例如，'low' 或 'high'）或整数令牌预算。有关详细信息，请参阅您各自聊天模型的集成页面或参考。

### 本地模型

LangChain 支持在您自己的硬件上本地运行模型。这对于数据隐私至关重要、您想要调用自定义模型或想要避免使用基于云的模型时产生的成本的场景很有用。Ollama 是在本地运行聊天和嵌入模型的最简单方法之一。

### 提示缓存

许多提供商提供提示缓存功能，以减少重复处理相同令牌的延迟和成本。这些功能可以是隐式的或显式的：

* 隐式提示缓存：如果请求命中缓存，提供商将自动传递成本节省。例如：OpenAI 和 Gemini。
* 显式缓存：提供商允许您手动指示缓存点以获得更大的控制或保证成本节省。例如：

  + ChatOpenAI（通过 prompt_cache_key）
  + Anthropic 的 AnthropicPromptCachingMiddleware
  + Gemini.
  + AWS Bedrock

提示缓存通常仅在超过最小输入令牌阈值时才会启动。有关详细信息，请参阅提供商页面。

缓存使用将反映在模型响应的使用元数据中。

### 服务器端工具使用

一些提供商支持服务器端工具调用循环：模型可以与网络搜索、代码解释器和其他工具交互，并在单个对话回合中分析结果。如果模型在服务器端调用工具，响应消息的内容将包括表示工具调用和结果的内容。访问响应的内容块将以提供商无关的格式返回服务器端工具调用和结果：

使用服务器端工具调用

```python
from langchain.chat_models import init_chat_model
model = init_chat_model("gpt-4.1-mini")
tool = {"type": "web_search"}
model_with_tools = model.bind_tools([tool])
response = model_with_tools.invoke("What was a positive news story from today?")
print(response.content_blocks)
```

结果

```
[
  {
    "type": "server_tool_call",
    "name": "web_search",
    "args": {
      "query": "positive news stories today",
      "type": "search"
    },
    "id": "ws_abc123"
  },
  {
    "type": "server_tool_result",
    "tool_call_id": "ws_abc123",
    "status": "success"
  },
  {
    "type": "text",
    "text": "Here are some positive news stories from today...",
    "annotations": [
      {
        "end_index": 410,
        "start_index": 337,
        "title": "article title",
        "type": "citation",
        "url": "..."
      }
    ]
  }
]
```

这表示单个对话回合；不需要像客户端工具调用那样传入相关的 ToolMessage 对象。有关可用工具和使用详情，请参阅给定提供商的集成页面。

### 速率限制

许多聊天模型提供商对给定时间段内可以进行的调用次数施加限制。如果您达到速率限制，您通常会收到提供商的速率限制错误响应，并且需要等待才能发出更多请求。为了帮助管理速率限制，聊天模型集成接受 rate_limiter 参数，可以在初始化期间提供以控制请求的速率。

### 基础 URL 和代理设置

您可以为实现 OpenAI Chat Completions API 的提供商配置自定义基础 URL。

model_provider="openai"（或直接使用 ChatOpenAI）针对官方 OpenAI API 规范。来自路由器和代理的提供商特定字段可能不会被提取或保留。对于 OpenRouter 和 LiteLLM，首选专用集成：

* 通过 ChatOpenRouter 的 OpenRouter（langchain-openrouter）
* 通过 ChatLiteLLM / ChatLiteLLMRouter 的 LiteLLM（langchain-litellm）

### 日志概率

某些模型可以通过在初始化模型时设置 logprobs 参数来配置返回表示给定令牌可能性的令牌级日志概率：

```python
model = init_chat_model(
    model="gpt-4.1",
    model_provider="openai"
).bind(logprobs=True)
response = model.invoke("Why do parrots talk?")
print(response.response_metadata["logprobs"])
```

### 令牌使用

许多模型提供商在调用响应中返回令牌使用信息。当可用时，此信息将包含在相应模型生成的 AIMessage 对象中。有关更多详细信息，请参阅消息指南。

一些提供商 API，特别是 OpenAI 和 Azure OpenAI 聊天完成，要求用户选择在流式上下文接收令牌使用数据。有关详细信息，请参阅集成指南的流式使用元数据部分。

您可以使用回调或上下文管理器跟踪应用程序中跨模型的聚合令牌计数，如下所示：

* 回调处理器
* 上下文管理器

```python
from langchain.chat_models import init_chat_model
from langchain_core.callbacks import UsageMetadataCallbackHandler

model_1 = init_chat_model(model="gpt-4.1-mini")
model_2 = init_chat_model(model="claude-haiku-4-5-20251001")

callback = UsageMetadataCallbackHandler()
result_1 = model_1.invoke("Hello", config={"callbacks": [callback]})
result_2 = model_2.invoke("Hello", config={"callbacks": [callback]})

print(callback.usage_metadata)
```

```
{
  'gpt-4.1-mini-2025-04-14': {
    'input_tokens': 8,
    'output_tokens': 10,
    'total_tokens': 18,
    'input_token_details': {'audio': 0, 'cache_read': 0},
    'output_token_details': {'audio': 0, 'reasoning': 0}
  },
  'claude-haiku-4-5-20251001': {
    'input_tokens': 8,
    'output_tokens': 21,
    'total_tokens': 29,
    'input_token_details': {'cache_read': 0, 'cache_creation': 0}
  }
}
```

```python
from langchain.chat_models import init_chat_model
from langchain_core.callbacks import get_usage_metadata_callback

model_1 = init_chat_model(model="gpt-4.1-mini")
model_2 = init_chat_model(model="claude-haiku-4-5-20251001")

with get_usage_metadata_callback() as cb:
    model_1.invoke("Hello")
    model_2.invoke("Hello")
    print(cb.usage_metadata)
```

```
{
  'gpt-4.1-mini-2025-04-14': {
    'input_tokens': 8,
    'output_tokens': 10,
    'total_tokens': 18,
    'input_token_details': {'audio': 0, 'cache_read': 0},
    'output_token_details': {'audio': 0, 'reasoning': 0}
  },
  'claude-haiku-4-5-20251001': {
    'input_tokens': 8,
    'output_tokens': 21,
    'total_tokens': 29,
    'input_token_details': {'cache_read': 0, 'cache_creation': 0}
  }
}
```

### 调用配置

调用模型时，您可以通过使用 RunnableConfig 字典的 config 参数传递额外的配置。这提供了对执行行为、回调和元数据跟踪的运行时控制。常见的配置选项包括：

带配置的调用

```python
response = model.invoke(
  "Tell me a joke",
  config={
    "run_name": "joke_generation",  # 此运行的自定义名称
    "tags": ["humor", "demo"],  # 用于分类的标签
    "metadata": {"user_id": "123"},  # 自定义元数据
    "callbacks": [my_callback_handler],  # 回调处理器
  }
)
```

这些配置值在以下情况下特别有用：

* 使用 LangSmith 跟踪进行调试
* 实现自定义日志记录或监控
* 控制生产环境中的资源使用
* 跟踪复杂管道中的调用

请参阅完整的 RunnableConfig 参考了解所有支持的属性。

### 可配置模型

您还可以通过指定 configurable_fields 创建运行时可配置模型。如果您未指定模型值，则默认情况下 'model' 和 'model_provider' 将是可配置的。

```python
from langchain.chat_models import init_chat_model

configurable_model = init_chat_model(temperature=0)

configurable_model.invoke(
  "what's your name",
  config={"configurable": {"model": "gpt-5-nano"}},  # 使用 GPT-5-Nano 运行
)

configurable_model.invoke(
  "what's your name",
  config={"configurable": {"model": "claude-sonnet-4-6"}},  # 使用 Claude 运行
)
```