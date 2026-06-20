# 企业知识库 AI 问答助手

这是一个适合校招 `AI 应用工程师` 岗位的作品集项目。  
它实现了一个完整的最小业务闭环：`文档上传 -> 文本解析 -> 切片向量化 -> 检索增强问答 -> 来源引用展示`。

项目目标不是训练大模型，而是证明你具备这些能力：

- `Python + FastAPI` 接口开发
- `OpenAI Compatible API` 集成
- `RAG / 知识库` 基础实现
- `FAISS + SQLite` 本地存储方案
- `业务落地表达` 与项目包装能力

## 功能特性

- 支持上传 `PDF / TXT / DOCX`
- 自动清洗文本并切片
- 使用向量检索进行知识库问答
- 回答时附带命中的来源片段
- 内置轻量问题分类：`制度类 / 产品类 / 操作类 / 通用类`
- 默认使用本地 hash embedding，避免上传入库依赖外部向量接口
- 命中不足时返回兜底回答：`知识库中未找到足够依据`

## 技术栈

- `FastAPI`
- `OpenAI Python SDK`
- `FAISS`
- `SQLite`
- `Jinja2 + 原生 JS`
- `pypdf / python-docx`

## 目录结构

```text
app/
  main.py
  config.py
  models.py
  schemas.py
  services/
  static/
  templates/
data/
tests/
requirements.txt
.env.example
```

## 快速启动

环境要求：`Python 3.9+`

1. 安装依赖

```bash
pip install -r requirements.txt
```

2. 配置环境变量

```bash
copy .env.example .env
```

编辑 `.env`，至少填入：

```env
OPENAI_API_KEY=your_api_key
OPENAI_BASE_URL=https://api.deepseek.com/v1
CHAT_MODEL=deepseek-v4-flash
EMBEDDING_MODEL=local-hash
```

说明：

- `CHAT_MODEL` 用于回答问题，可以填 `DeepSeek / OpenAI / Qwen` 等兼容模型
- `EMBEDDING_MODEL=local-hash` 表示使用本地 embedding，不消耗向量接口额度，也不依赖平台是否提供 embedding 模型
- 如果后续有可用的在线 embedding 模型，再替换它即可

3. 启动应用

```bash
uvicorn app.main:app --reload
```

打开浏览器访问：

```text
http://127.0.0.1:8000
```

## 推荐演示文档

建议准备 3 类中文文档，方便展示分类增强的效果：

- `公司制度`：请假、报销、考勤、审批流程
- `产品手册`：功能说明、参数、定价
- `操作 FAQ`：常见使用步骤、报错处理

## 推荐演示问题

1. `请假审批流程是什么？`
2. `这款产品的主要功能和参数有哪些？`
3. `如果系统安装失败应该怎么处理？`

## 面试时可以怎么讲

### 一句话介绍

我做了一个企业知识库 AI 问答助手，支持上传企业内部文档，通过向量检索把相关片段提供给大模型生成回答，并展示引用来源，避免只做一个普通聊天机器人 demo。

### 核心技术亮点

- 用 `FastAPI` 封装上传、问答、文档列表接口
- 用 `FAISS` 做本地向量检索，降低部署复杂度
- 用 `SQLite` 存文档元信息和问答记录
- 增加了轻量分类逻辑，先判断问题属于制度类、产品类还是操作类，再缩小检索范围
- 默认使用本地 hash embedding，减少外部依赖，保证上传入库稳定
- 加入兜底机制，避免知识库没有依据时直接胡编

### 为什么适合 AI 应用工程师岗位

因为这个项目覆盖了岗位里最常见的落地能力：

- 模型 API 集成
- 知识库搭建
- 工作流设计
- 数据处理
- Web 应用实现
- 面向业务场景的方案表达

## 已知限制

- 当前默认单用户、本地运行
- 重复上传只按文件名简单处理
- 没有复杂权限和监控
- 当前本地 embedding 适合演示和项目练手，不适合生产级召回效果

## 后续可扩展方向

- 接入飞书或企业微信机器人
- 支持多轮对话上下文
- 增加文档摘要和 FAQ 自动生成
- 替换为 Milvus / pgvector 等更完整的向量存储
- 增加管理后台和用户权限
