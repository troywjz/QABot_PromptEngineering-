# QABot Prompt Engineering

## 中文说明

这是一个面向教育和多学科问答场景的提示词工程项目。项目重点不是绑定某一个模型厂商，而是围绕"如何设计、管理、测试和优化 Prompt"搭建一套可运行的问答原型。用户输入学习问题后，系统会自动识别学科领域，调用兼容的大模型 API，并要求模型返回结构化结果，包括直接答案、详细解析、涉及章节和知识点。

只要目标服务兼容当前客户端使用的 Anthropic messages 请求/响应格式，就可以接入不同模型服务。使用时只需要在 `.env` 中正确填写请求地址、API Key 和模型名称。

### 1. 项目实现的功能

1. 提供网页端问答界面，支持多轮对话（带会话记忆）。
2. 支持普通问答接口和 SSE 流式问答接口。
3. 通过环境变量配置模型 API 请求地址、API Key 和模型名称。
4. 使用 Prompt 约束模型输出结构化字段：`answer`、`analysis`、`chapter`、`knowledge_point`。
5. 自动识别问题所属学科领域（13 个领域），并在 Prompt 中拼接学科专属提示。
6. 支持 Prompt 版本管理，便于对比不同 Prompt 的效果。
7. 内置 40 条跨学科测试用例和评估器，从格式正确性、字段完整度、领域匹配和关键词命中率四个维度评分。
8. 评估流程自动记录 Bad Case 并生成改进建议报告。
9. 使用 SQLite 记录问答日志、耗时、原始响应、领域和错误信息，便于复盘和优化。
10. 使用 `.env` 管理本地敏感配置，避免把 API Key 提交到 Git。

支持的学科领域：数学、物理、化学、生物、语文、英语、历史、地理、会计、法律、编程、嵌入式开发、集成电路设计。

### 2. 拉取项目后的配置方式

1. 克隆项目：

```bash
git clone https://github.com/troywjz/QABot_PromptEngineering-.git
cd QABot_PromptEngineering-
```

2. 创建并激活 Python 虚拟环境：

```bash
python -m venv .venv
.venv\Scripts\activate
```

3. 安装依赖：

```bash
pip install -r requirements.txt
```

4. 复制环境变量模板：

```bash
copy .env.example .env
```

5. 打开 `.env`，填写模型服务配置：

```env
LLM_API_KEY=your_api_key_here
LLM_API_URL=https://your-provider.example/anthropic/v1/messages
LLM_MODEL=your_model_name
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
TYPEWRITER_SPEED=10
```

其中 `LLM_API_URL`、`LLM_API_KEY`、`LLM_MODEL` 可以替换为你自己的兼容模型服务配置。

环境变量说明：

| 变量名 | 含义 |
| --- | --- |
| `LLM_API_KEY` | 模型服务的 API Key，用于接口鉴权。真实 Key 只应放在本地 `.env`，不要提交到 Git。 |
| `LLM_API_URL` | 模型服务的请求地址。当前客户端需要 Anthropic messages 兼容接口。 |
| `LLM_MODEL` | 要调用的模型名称，必须与目标服务支持的模型名一致。 |
| `SERVER_HOST` | 后端服务监听地址。`0.0.0.0` 表示允许本机和局域网访问；只想本机访问可改为 `127.0.0.1`。 |
| `SERVER_PORT` | 后端服务监听端口。默认是 `8000`，如果端口被占用可以改成 `8001` 等。 |
| `TYPEWRITER_SPEED` | 前端打字机效果速度，数值越小显示越快。 |

### 3. 启动服务

1. 直接运行入口文件：

```bash
python src/main.py
```

2. 或使用 Uvicorn 启动：

```bash
python -m uvicorn src.main:app --host 127.0.0.1 --port 8000
```

3. 打开浏览器访问：

```text
http://127.0.0.1:8000
```

4. 健康检查接口：

```text
http://127.0.0.1:8000/api/health
```

### 4. API 接口说明

| 接口 | 方法 | 说明 |
| --- | --- | --- |
| `/api/chat` | POST | 普通问答，请求体 `{"question": "...", "session_id": "可选"}` |
| `/api/chat/stream` | POST | SSE 流式问答，请求体同上 |
| `/api/session/new` | POST | 创建新会话，返回 `session_id` |
| `/api/session/{id}/history` | GET | 获取会话历史 |
| `/api/session/{id}` | DELETE | 删除会话 |
| `/api/session/stats` | GET | 查看活跃会话统计 |
| `/api/config` | GET | 获取前端配置 |
| `/api/health` | GET | 健康检查 |

### 5. 运行 Prompt 评估

评估脚本会直接调用模型 API，不需要先启动主服务。它会复用项目中的 Prompt、测试用例、模型客户端和评估器，并把结果保存到 `logs/evaluation_results.json`。评估中发现的问题会自动记录为 Bad Case 并生成改进建议报告到 `logs/bad_cases/improvement_report.md`。

仅查看将要运行的用例，不调用模型：

```bash
python scripts/evaluate_prompts.py --limit 3 --dry-run
```

运行前 3 条测试用例：

```bash
python scripts/evaluate_prompts.py --limit 3
```

按学科或难度筛选：

```bash
python scripts/evaluate_prompts.py --domain accounting
python scripts/evaluate_prompts.py --difficulty hard
```

仅查看已有 Bad Case 改进报告（不调用模型）：

```bash
python scripts/evaluate_prompts.py --report-only
```

### 6. 项目结构

```
src/
  main.py                          # FastAPI 入口，注册所有接口
  services/
    qa_service.py                  # 问答服务核心逻辑（领域识别、Prompt 拼装、调用模型、解析响应）
    classifier.py                  # 学科领域分类器（13 个领域的关键词 + 正则匹配）
    conversation.py                # 多轮对话会话管理
  llm/
    llm_client.py                  # 通用 LLM 客户端（Anthropic messages 兼容格式）
  models/
    qa_response.py                 # Pydantic 数据模型（请求 / 响应结构）
  prompt/
    qa_prompts.py                  # 默认 Prompt 模板
    prompts/
      prompt_manager.py            # Prompt 版本管理器
      test_cases.py                # 测试用例集（40 条，覆盖 13 个领域）
  evaluation/
    evaluator.py                   # 评估器（格式 + 字段 + 领域 + 关键词命中率）
    bad_case.py                    # Bad Case 收集与改进建议报告生成
  logs/
    logger.py                      # SQLite 问答日志记录器
scripts/
  evaluate_prompts.py              # 评估脚本入口
  test_server.py                   # 服务启动测试
templates/
  index.html                       # 前端页面（支持多轮对话、流式展示）
```

### 7. 开源协议

本项目使用 MIT License。你可以自由使用、修改和分发本项目代码，但需要保留原始版权和许可证声明。

## English

This is a prompt engineering project for educational Q&A scenarios. The project is not tied to a single model provider. Instead, it provides a runnable prototype for designing, managing, testing, and improving prompts. After a user enters a learning question, the system automatically identifies the subject domain, calls a compatible large language model API, and asks the model to return structured fields, including the direct answer, detailed explanation, related chapter, and knowledge point.

Any model service can be used as long as it is compatible with the Anthropic-style messages request and response format used by the current client. To switch providers, configure the request URL, API key, and model name in `.env`.

### 1. Features

1. Provides a web-based Q&A interface with multi-turn conversation support.
2. Supports both normal chat and SSE streaming chat APIs.
3. Configures the model API URL, API key, and model name through environment variables.
4. Uses prompts to constrain model output into structured fields: `answer`, `analysis`, `chapter`, and `knowledge_point`.
5. Automatically identifies the subject domain of each question (13 domains) and prepends domain-specific prompt hints.
6. Supports prompt version management for comparing prompt behavior.
7. Includes 40 cross-domain test cases and an evaluator scoring on format, field completeness, domain accuracy, and keyword hit rate.
8. Automatically records bad cases during evaluation and generates improvement reports.
9. Records chat logs, latency, raw responses, domain, and errors with SQLite for review and iteration.
10. Uses `.env` for local sensitive configuration to avoid committing API keys to Git.

Supported domains: math, physics, chemistry, biology, Chinese, English, history, geography, accounting, law, programming, embedded systems, IC design.

### 2. Configuration After Cloning

1. Clone the repository:

```bash
git clone https://github.com/troywjz/QABot_PromptEngineering-.git
cd QABot_PromptEngineering-
```

2. Create and activate a Python virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Copy the environment variable template:

```bash
copy .env.example .env
```

5. Open `.env` and fill in the model service settings:

```env
LLM_API_KEY=your_api_key_here
LLM_API_URL=https://your-provider.example/anthropic/v1/messages
LLM_MODEL=your_model_name
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
TYPEWRITER_SPEED=10
```

`LLM_API_URL`, `LLM_API_KEY`, and `LLM_MODEL` can be replaced with your own compatible model service settings.

Environment variables:

| Name | Description |
| --- | --- |
| `LLM_API_KEY` | API key for model service authentication. Put the real key only in local `.env`; do not commit it to Git. |
| `LLM_API_URL` | Request URL of the model service. The current client expects an Anthropic messages-compatible API. |
| `LLM_MODEL` | Model name to call. It must match a model supported by the target service. |
| `SERVER_HOST` | Backend host address. `0.0.0.0` allows access from localhost and the local network; use `127.0.0.1` for local-only access. |
| `SERVER_PORT` | Backend service port. The default is `8000`; change it to `8001` or another free port if needed. |
| `TYPEWRITER_SPEED` | Frontend typewriter effect speed. Smaller values display faster. |

### 3. Start the Service

1. Run the entry file directly:

```bash
python src/main.py
```

2. Or start with Uvicorn:

```bash
python -m uvicorn src.main:app --host 127.0.0.1 --port 8000
```

3. Open the browser:

```text
http://127.0.0.1:8000
```

4. Health check endpoint:

```text
http://127.0.0.1:8000/api/health
```

### 4. Run Prompt Evaluation

The evaluation script calls the model API directly, so the main web service does not need to be running. It reuses the project prompts, test cases, model client, and evaluator, then saves the results to `logs/evaluation_results.json`. Issues found during evaluation are automatically recorded as bad cases, with improvement reports saved to `logs/bad_cases/improvement_report.md`.

List selected cases without calling the model:

```bash
python scripts/evaluate_prompts.py --limit 3 --dry-run
```

Run the first 3 test cases:

```bash
python scripts/evaluate_prompts.py --limit 3
```

Filter by domain or difficulty:

```bash
python scripts/evaluate_prompts.py --domain accounting
python scripts/evaluate_prompts.py --difficulty hard
```

View existing bad case improvement report without running evaluation:

```bash
python scripts/evaluate_prompts.py --report-only
```

### 5. License

This project is licensed under the MIT License. You may freely use, modify, and distribute the code, provided that the original copyright and license notice are retained.
