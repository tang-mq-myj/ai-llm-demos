# 🤖 AI 大模型应用开发学习项目

> 从数据结构到 AI 应用开发的完整学习路线，包含 6 个循序渐进的实战 Demo。
> 适合有 Python 基础、想入行 AI 应用开发方向的同学。

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

---

## 📚 项目介绍

本项目按照**学习路径由浅入深**组织了 6 个 Demo，覆盖 AI 大模型应用开发的核心知识点：
数据结构基础 → 文本向量化 → RAG 检索增强 → Function Calling → AI Agent → 多轮对话记忆管理。

每个 Demo 都是**纯 Python 实现**，零第三方依赖（`py 文件名.py` 即可运行），
先理解底层原理，再上手 LangChain/Dify 等框架时会更轻松。

---

## 🚀 快速开始

### 环境要求
- Python 3.9+

### 运行方式

```bash
# 克隆项目
git clone https://github.com/tang-mq-myj/ai-llm-demos.git
cd ai-llm-demos

# 运行任意 Demo
python 01_链表.py
python 03_RAG检索增强.py
```

---

## 📁 项目结构 & 学习路线

按 **01 → 06** 的顺序学习，每个项目都是前一个的进阶：

| 序号 | 文件 | 主题 | 核心知识点 | 重要程度 |
|:---:|------|------|-----------|:--------:|
| 01 | [01_链表.py](01_链表.py) | 数据结构基础 | 链表增删改查（add/append/insert/remove/search/travel/is_empty/length） | ⭐⭐⭐⭐ |
| 02 | [02_Embedding向量搜索.py](02_Embedding向量搜索.py) | 向量化原理 | TF-IDF 词频向量 + 余弦相似度 + Top-K 检索 + 语义关系可视化 | ⭐⭐⭐⭐⭐ |
| 03 | [03_RAG检索增强.py](03_RAG检索增强.py) | RAG 检索增强生成 | 文档加载 → 向量化 → 相似度检索 → 上下文组装 → Prompt 生成 | ⭐⭐⭐⭐⭐ |
| 04 | [04_FunctionCalling.py](04_FunctionCalling.py) | 函数调用 | 函数 Schema 注册 → 意图解析 → 参数提取 → 工具执行（Agent 的核心能力） | ⭐⭐⭐⭐⭐ |
| 05 | [05_AIAgent.py](05_AIAgent.py) | AI 智能体 | 感知 → 思考(选择工具) → 行动(调用工具) → 观察(获取结果) 的 ReAct 循环 | ⭐⭐⭐⭐⭐ |
| 06 | [06_多轮对话记忆管理.py](06_多轮对话记忆管理.py) | 对话系统 | Token 计数 + 上下文窗口截断 + 滑动窗口记忆 + 有/无记忆对比 | ⭐⭐⭐⭐ |

### 架构关系图

```
01_链表.py (数据结构)
        ↓
02_Embedding向量搜索.py (RAG 的底层原理：文档如何匹配问题)
        ↓
03_RAG检索增强.py (基于 Embedding：检索 + 生成)
        ↓
04_FunctionCalling.py (Agent 的底层原理：模型如何调用工具)
        ↓
05_AIAgent.py (基于 Function Calling：工具调用循环)
        ↓
06_多轮对话记忆管理.py (所有聊天机器人的基础：如何记住上下文)
```

---

## 🧩 各 Demo 功能说明

### 01_链表.py — 单链表实现
完整实现 8 个链表操作方法，是学习数据结构的入门项目。

**包含方法**：
- `is_empty()` / `length()` — 状态查询
- `travel()` — 遍历打印
- `add(item)` / `append(item)` — 头尾添加
- `insert(pos, item)` — 指定位置插入
- `remove(item)` — 删除节点
- `search(item)` — 查找节点是否存在

---

### 02_Embedding向量搜索.py — 语义搜索原理
手写 **TF-IDF 向量化** + **余弦相似度计算**，理解大模型检索的底层逻辑。
内置 5 篇文档知识库，支持：
- 语义相似度检索（Top-K）
- 文档间语义关系图可视化
- 相似度矩阵打印

**运行效果**：
```
查询：Python适合做什么？
  Top1 (相似度 0.5387)：Python是一种简单易学的编程语言...
  Top2 (相似度 0.3454)：链表是一种常见的线性数据结构...
```

---

### 03_RAG检索增强.py — 企业级知识库问答基础
完整实现 **RAG 流程**：文档加载 → 向量化 → 相似度检索 → 上下文组装 → LLM 生成回答。
是目前 AI 应用中**最常用、最实用**的技能。

**核心流程**：
```
用户提问
  → 计算提问向量
  → 在向量库中检索 Top-K 相关文档
  → 将文档拼入 Prompt 作为上下文
  → 让 LLM 基于知识库回答
```

**运行效果**：
```
问：RAG是什么意思？
命中：文档3 (相似度 0.2539)
[模拟LLM回答] 根据知识库，RAG指的是检索增强生成...
```

---

### 04_FunctionCalling.py — 让 LLM 调用你的代码
模拟大模型的 **Function Calling** 能力：注册多个工具函数，让 LLM 根据用户意图
自动选择调用哪个函数、提取什么参数，最后执行并返回结果。

**内置工具**：
- `get_current_time()` — 查询当前时间
- `get_weather(city)` — 查询指定城市天气
- `calculate_expression(expr)` — 数学表达式计算
- `send_email(to, subject, body)` — 发送邮件

**运行效果**：
```
用户：北京天气怎么样？
→ 选择工具 get_weather(city="北京")
→ 执行结果：北京今天晴，28℃，湿度45%
```

---

### 05_AIAgent.py — AI 智能体（ReAct 模式）
基于 Function Calling 实现真正的 **Agent 循环**：
感知用户输入 → 思考选择工具 → 执行行动 → 观察结果 → 生成最终回答。
内置 4 个工具：计算器、时间查询、字数统计、知识库检索。

**核心循环**：
```
[思考] 用户意图是什么？需要什么工具？
[行动] 调用工具执行
[观察] 获取工具返回结果
[回答] 生成最终回答
```

---

### 06_多轮对话记忆管理.py — 聊天机器人的"大脑"
实现对话系统中最关键的**记忆管理**：
- Token 计数器（估算输入的 token 数）
- 上下文滑动窗口截断（超过最大 token 自动删除最旧消息）
- 有记忆 vs 无记忆对比演示

**运行效果**：
```
你：我叫小明
AI：你好小明！很高兴认识你！
...
你：我叫什么名字？
AI：你叫小明，我记着呢！
```

---

## 🐳 Docker 部署

项目包含 [Dockerfile](Dockerfile)，可以直接容器化运行：

```bash
# 构建镜像
docker build -t ai-llm-demos .

# 运行指定 Demo
docker run --rm ai-llm-demos python 03_RAG检索增强.py
```

---

## 🗺️ 学习资源推荐

| 方向 | 资源 |
|------|------|
| 大模型 API | [OpenAI](https://platform.openai.com) / [通义千问](https://dashscope.aliyun.com) / [智谱GLM](https://open.bigmodel.cn) |
| Prompt 工程 | [OpenAI Prompt Guide](https://platform.openai.com/docs/guides/prompt-engineering) |
| RAG 框架 | [LangChain](https://python.langchain.com) / [LlamaIndex](https://www.llamaindex.ai/) |
| 低代码平台 | [Dify](https://dify.ai/)（自部署、完全开源） |
| 向量数据库 | [Chroma](https://www.trychroma.com/) / [FAISS](https://github.com/facebookresearch/faiss) / [Milvus](https://milvus.io/) |
| 模型社区 | [HuggingFace](https://huggingface.co/) / [ModelScope 魔搭](https://modelscope.cn/) |

---

## 📝 后续学习建议

完成这 6 个 Demo 后，建议继续：

1. **进阶框架**：用 LangChain 重构 RAG 和 Agent 项目
2. **完整项目**：选一个做简历项目（企业知识库问答 / AI 智能客服 / 文档处理助手）
3. **工程化**：加上 FastAPI 后端 + Streamlit 前端 + Docker 部署
4. **求职准备**：把 GitHub 仓库链接写进简历，准备 2-3 个项目的详细讲解

---

## 📄 License

MIT License - 欢迎学习、Fork、二次开发。如果对你有帮助，点个 ⭐ Star 就好~
