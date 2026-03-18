# LangSmith 部署

当您准备将 LangChain 代理部署到生产环境时，LangSmith 提供了一个专为代理工作负载设计的托管平台。传统的托管平台是为无状态、短期运行的 Web 应用程序构建的，而 LangGraph 则专门为需要持久状态和后台执行的有状态、长期运行的代理而设计。LangSmith 处理基础设施、扩展和运营问题，因此您可以直接从您的存储库部署。

## 前提条件

在开始之前，请确保您拥有以下内容：

* GitHub 账户
* LangSmith 账户（免费注册）

## 部署您的代理

### 1. 在 GitHub 上创建存储库

您的应用程序代码必须位于 GitHub 存储库中才能在 LangSmith 上部署。支持公共和私有存储库。对于此快速入门，请首先按照本地服务器设置指南确保您的应用程序与 LangGraph 兼容。然后，将您的代码推送到存储库。

### 2. 部署到 LangSmith

1. 导航到 LangSmith 部署

登录 LangSmith。在左侧边栏中，选择 Deployments。

2. 创建新部署

点击 + New Deployment 按钮。将打开一个窗格，您可以在其中填写必填字段。

3. 链接存储库

如果您是首次用户或添加尚未连接的私有存储库，请点击 Add new account 按钮并按照说明连接您的 GitHub 账户。

4. 部署存储库

选择您的应用程序的存储库。点击 Submit 进行部署。这可能需要大约 15 分钟才能完成。您可以在 Deployment details 视图中检查状态。

### 3. 在 Studio 中测试您的应用程序

一旦您的应用程序部署完成：

1. 选择您刚刚创建的部署以查看更多详细信息。
2. 点击右上角的 Studio 按钮。Studio 将打开以显示您的图。

### 4. 获取部署的 API URL

1. 在 LangGraph 的 Deployment details 视图中，点击 API URL 将其复制到剪贴板。
2. 点击 URL 将其复制到剪贴板。

### 5. 测试 API

现在您可以测试 API：

* Python
* Rest API

1. 安装 LangGraph Python：

```
pip install langgraph-sdk
```

2. 向代理发送消息：

```python
from langgraph_sdk import get_sync_client  # 或 get_client 用于异步
client = get_sync_client(url="your-deployment-url", api_key="your-langsmith-api-key")
for chunk in client.runs.stream(
    None,  # 无线程运行
    "agent",  # 代理名称。在 langgraph.json 中定义。
    input={
        "messages": [{
            "role": "human",
            "content": "What is LangGraph?",
        }],
    },
    stream_mode="updates",
):
    print(f"Receiving new event of type: {chunk.event}...")
    print(chunk.data)
    print("\n\n")
```

```bash
curl -s --request POST \
  --url <DEPLOYMENT_URL>/runs/stream \
  --header 'Content-Type: application/json' \
  --header "X-Api-Key: <LANGSMITH API KEY> \
  --data "{ \
    \"assistant_id\": \"agent\", `# Name of agent. Defined in langgraph.json.` \
    \"input\": { \
      \"messages\": [ { \"role\": \"human\", \"content\": \"What is LangGraph?\" } ] \
    }, \
    \"stream_mode\": \"updates\" \
  }"
```

LangSmith 提供其他托管选项，包括自托管和混合托管。有关更多信息，请参阅平台设置概述。