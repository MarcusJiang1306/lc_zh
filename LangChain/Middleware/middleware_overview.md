# 中间件概述 (Middleware Overview)

在每一步控制和自定义代理执行

中间件提供了一种更紧密地控制代理内部发生的事情的方法。中间件对于以下情况很有用：

* 通过日志记录、分析和调试跟踪代理行为。
* 转换提示、工具选择和输出格式。
* 添加重试、回退和提前终止逻辑。
* 应用速率限制、护栏和PII（个人身份信息）检测。

通过将中间件传递给 create_agent 来添加中间件：

```python
from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware, HumanInTheLoopMiddleware

agent = create_agent(
    model="gpt-4.1",
    tools=[...],
    middleware=[
        SummarizationMiddleware(...),
        HumanInTheLoopMiddleware(...)
    ],
)
```

## 代理循环

核心代理循环包括调用模型、让模型选择要执行的工具，然后在模型不再调用工具时完成。中间件在这些步骤的前后暴露钩子：

## 附加资源

## 内置中间件

探索常见用例的内置中间件。

## 自定义中间件

使用钩子和装饰器构建自己的中间件。

## 中间件 API 参考

中间件的完整 API 参考。

## 测试代理

使用 LangSmith 测试您的代理。