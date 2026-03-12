# API 设计清单

## 1. 文档目的

本文基于以下内容整理完整 API 设计清单：

- 当前 `Streamlit` 前端实现
- 现有 `backend/` 中的服务与数据库能力
- [前端重构设计说明](./前端重构设计说明.md)
- 高保真原型 [proto.html](./prototype/proto.html)

目标是为后续前后端分离重构提供一份**可以直接进入接口实施拆解**的清单，解决以下问题：

- 前端每个页面到底依赖哪些接口；
- 每个接口的请求和响应结构应该是什么；
- 当前后端已有哪部分能力可以直接复用；
- 哪些接口需要新增 API 聚合层或异步任务层。

---

## 2. 设计原则

### 2.1 总体原则

- API 按业务域拆分，不按数据库表直接暴露；
- 尽量复用现有 Python 业务逻辑，不在接口层重写业务；
- 前端需要的是“页面可直接消费的数据”，不是原始 ORM 结构；
- 对复杂页面优先提供聚合接口，而不是让前端拼多个低层接口；
- 长耗时任务必须支持异步状态查询。

### 2.2 推荐后端形态

建议新增 `FastAPI` 接口层，挂在现有 `backend/` 之上。

建议基础前缀：

- `/api/auth`
- `/api/dashboard`
- `/api/documents`
- `/api/chat`
- `/api/quiz`
- `/api/graph`
- `/api/settings`

### 2.3 响应规范建议

建议统一响应风格：

```json
{
  "success": true,
  "message": "ok",
  "data": {}
}
```

错误响应建议：

```json
{
  "success": false,
  "message": "用户名或密码错误",
  "error_code": "AUTH_INVALID_CREDENTIALS"
}
```

### 2.4 认证建议

当前项目已使用 Cookie + HMAC 登录保持。前后端分离阶段建议优先沿用 Cookie Session 方案，不要在首轮迁移里引入新的复杂认证体系。

---

## 3. 页面与接口依赖总表

| 页面 | 核心接口 |
|---|---|
| 主页（未登录态） | `POST /api/auth/login` `POST /api/auth/register` `GET /api/auth/session` |
| 仪表盘 | `GET /api/dashboard/summary` |
| 智能问答 | `GET /api/chat/conversations` `GET /api/chat/conversations/{id}` `POST /api/chat/conversations` `POST /api/chat/message` `POST /api/chat/socratic-summary` |
| 文档管理 | `GET /api/documents` `POST /api/documents/upload` `GET /api/documents/tasks/{taskId}` `DELETE /api/documents/{id}` |
| 测验练习 | `GET /api/quiz/statistics` `GET /api/quiz/topics` `GET /api/quiz/wrong-questions` `GET /api/quiz/history` `POST /api/quiz/generate` `POST /api/quiz/submit` `POST /api/quiz/wrong-questions/{id}/retry` |
| 知识图谱 | `POST /api/graph/build` `GET /api/graph/current` `GET /api/graph/search` `GET /api/graph/entities/{id}` |
| 设置 | `GET /api/settings/user` `POST /api/settings/password` `GET /api/settings/model-preferences` `POST /api/settings/model-preferences` `GET /api/settings/system-summary` `POST /api/settings/data/clear` |

---

## 4. 数据模型约定

以下为接口层建议暴露的核心 DTO，而不是数据库原始模型。

## 4.1 User DTO

```json
{
  "id": "uuid",
  "username": "zhangsan",
  "display_name": "张同学",
  "created_at": "2026-03-12T10:20:30Z",
  "last_login": "2026-03-12T11:00:00Z",
  "is_active": true
}
```

## 4.2 Document DTO

```json
{
  "id": "uuid",
  "filename": "概率统计期中复习.pdf",
  "title": "概率统计期中复习.pdf",
  "description": null,
  "file_type": "pdf",
  "file_size": 1835021,
  "process_status": "completed",
  "chunk_count": 46,
  "upload_time": "2026-03-10T08:00:00Z"
}
```

## 4.3 Conversation DTO

```json
{
  "id": "uuid",
  "title": "贝叶斯公式怎么理解",
  "mode": "normal",
  "created_at": "2026-03-12T10:00:00Z",
  "updated_at": "2026-03-12T10:02:00Z",
  "is_active": true
}
```

## 4.4 Message DTO

```json
{
  "id": "uuid",
  "role": "assistant",
  "content": "可以把它理解成……",
  "citations": [
    {
      "index": 1,
      "filename": "概率统计期中复习.pdf",
      "chunk_id": "uuid",
      "snippet": "……"
    }
  ],
  "created_at": "2026-03-12T10:02:00Z"
}
```

## 4.5 QuizQuestion DTO

```json
{
  "attempt_id": "uuid",
  "question_type": "single",
  "question": "检测为阳性时真正患病的概率需要用哪类公式推断？",
  "options": ["A. 全概率公式", "B. 贝叶斯公式", "C. 乘法公式"],
  "correct_answer": ["B"],
  "explanation": "……",
  "knowledge_points": ["贝叶斯公式"],
  "difficulty": "medium",
  "user_answer": null,
  "is_correct": null
}
```

## 4.6 Graph DTO

```json
{
  "graph_key": "user_xxx_all_docs",
  "scope": "all_documents",
  "entities": [
    {
      "id": "bayes_formula",
      "name": "贝叶斯公式",
      "type": "formula",
      "description": "……",
      "document_ids": ["doc-1"]
    }
  ],
  "relations": [
    {
      "id": "rel-1",
      "source_id": "bayes_formula",
      "target_id": "posterior_probability",
      "type": "defines",
      "description": "……"
    }
  ],
  "meta": {
    "entity_count": 36,
    "relation_count": 52
  }
}
```

---

## 5. 认证域 API

## 5.1 `POST /api/auth/register`

### 用途

注册账号，对应主页注册表单。

### 页面依赖

- 主页未登录态

### 请求体

```json
{
  "username": "zhangsan",
  "password": "123456",
  "confirm_password": "123456",
  "display_name": "张同学"
}
```

### 成功响应

```json
{
  "success": true,
  "message": "注册成功",
  "data": {
    "user": {
      "id": "uuid",
      "username": "zhangsan",
      "display_name": "张同学"
    }
  }
}
```

### 错误场景

- 用户名少于 3 个字符
- 密码少于 6 个字符
- 两次密码不一致
- 用户名已存在

### 后端映射

- `backend/auth/auth_service.py:54` `AuthService.register`
- `backend/database/crud.py:47` `create_user`
- `backend/database/crud.py:59` `get_user_by_username`

### 是否需要新增 API 层

需要。

原因：当前服务返回 `(success, message, user)`，需要转成标准 HTTP 响应。

---

## 5.2 `POST /api/auth/login`

### 用途

登录账号，对应主页登录表单。

### 页面依赖

- 主页未登录态

### 请求体

```json
{
  "username": "zhangsan",
  "password": "123456"
}
```

### 成功响应

```json
{
  "success": true,
  "message": "登录成功",
  "data": {
    "user": {
      "id": "uuid",
      "username": "zhangsan",
      "display_name": "张同学"
    }
  }
}
```

### 行为要求

- 服务端写入登录 Cookie
- 更新最近登录时间

### 后端映射

- `backend/auth/auth_service.py:99` `AuthService.login`
- `backend/database/crud.py:69` `update_user_login`

### 是否需要新增 API 层

需要。

另需把当前 `auth_cookie.py` 的 Cookie 写入逻辑转成 API 层中间件或响应封装。

---

## 5.3 `POST /api/auth/logout`

### 用途

退出登录，清理登录状态。

### 页面依赖

- 仪表盘
- 全局导航

### 请求体

无

### 成功响应

```json
{
  "success": true,
  "message": "已退出登录",
  "data": null
}
```

### 后端映射

当前无专门后端方法。

### 是否需要新增 API 层

需要新增。

它主要负责：

- 清理 Cookie
- 清理会话态

---

## 5.4 `GET /api/auth/session`

### 用途

页面初始化时恢复登录态。

### 页面依赖

- 全局入口
- 页面刷新恢复

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "authenticated": true,
    "user": {
      "id": "uuid",
      "username": "zhangsan",
      "display_name": "张同学"
    }
  }
}
```

### 未登录响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "authenticated": false,
    "user": null
  }
}
```

### 后端映射

- `backend/database/crud.py:64` `get_user_by_id`

### 是否需要新增 API 层

需要。

它对应当前 `restore_user_from_cookie` 的能力，需要在 API 层做 Cookie 解析和用户恢复。

---

## 6. 仪表盘域 API

## 6.1 `GET /api/dashboard/summary`

### 用途

获取仪表盘展示所需全部聚合数据。

### 页面依赖

- 登录后仪表盘

### 请求参数

无，基于当前登录用户。

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "metrics": {
      "docs_count": 12,
      "mastered_count": 38,
      "total_knowledge_points": 61,
      "total_quiz": 146,
      "correct_count": 118,
      "wrong_count": 9
    },
    "top_weak_point": "贝叶斯公式",
    "activities": [
      {
        "type": "document",
        "icon": "📄",
        "time": "2026-03-12T10:00:00Z",
        "time_str": "18 分钟前",
        "content": "上传了文档《概率统计期中复习》"
      }
    ],
    "recommendation": {
      "type": "weak_point",
      "title": "建议优先专项训练",
      "description": "检测到你在贝叶斯公式模块错误率偏高",
      "target_route": "/quiz",
      "preset_topics": ["贝叶斯公式"]
    }
  }
}
```

### 后端映射

现有逻辑在：

- `app/主页.py` 中的 `get_dashboard_data(user_id)`
- 依赖：
  - `get_user_documents`
  - `get_user_conversations`
  - `get_quiz_statistics`
  - `get_recent_wrong_questions`
  - `get_user_knowledge_states`
  - `get_user_weak_points`

### 是否需要新增 API 层

需要新增聚合接口。

这个接口不建议让前端分别请求多个资源后自行拼装。

---

## 7. 文档域 API

## 7.1 `GET /api/documents`

### 用途

获取当前用户文档列表。

### 页面依赖

- 文档管理
- 智能问答文档范围选择
- 知识图谱文档选择
- 测验练习文档范围选择

### 查询参数

- `status`：可选，`completed / processing / failed / pending`

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "documents": [
      {
        "id": "doc-1",
        "filename": "概率统计期中复习.pdf",
        "file_type": "pdf",
        "file_size": 1835021,
        "process_status": "completed",
        "chunk_count": 46,
        "upload_time": "2026-03-10T08:00:00Z"
      }
    ],
    "stats": {
      "total": 12,
      "completed": 10,
      "processing": 2,
      "failed": 0
    }
  }
}
```

### 后端映射

- `backend/database/crud.py:103` `get_user_documents`

### 是否需要新增 API 层

需要少量聚合。

文档列表已有，统计值在 API 层汇总即可。

---

## 7.2 `POST /api/documents/upload`

### 用途

上传一批文档并创建处理任务。

### 页面依赖

- 文档管理

### 请求类型

- `multipart/form-data`

字段：

- `files[]`

### 成功响应

```json
{
  "success": true,
  "message": "上传成功，已开始处理",
  "data": {
    "tasks": [
      {
        "task_id": "task-1",
        "document_id": "doc-1",
        "filename": "概率统计期中复习.pdf",
        "status": "queued"
      }
    ]
  }
}
```

### 后端映射

当前逻辑分散在：

- `app/pages/2_文档管理.py`
  - 保存文件
  - 创建数据库记录
  - 解析
  - 分块
  - 向量化
  - 更新状态

依赖：

- `create_document`
- `update_document_status`
- `create_chunks`
- `VectorStore.add_chunks`
- `DocumentParser.parse`
- `SmartChunker.chunk_document`

### 是否需要新增 API 层

需要新增，且建议抽成异步任务接口。

原因：

- 上传处理链路长；
- 前端需要逐文件进度；
- 不能让一个 HTTP 请求长时间阻塞。

---

## 7.3 `GET /api/documents/tasks/{taskId}`

### 用途

轮询单个文档处理任务状态。

### 页面依赖

- 文档管理处理进度区

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "task_id": "task-1",
    "document_id": "doc-1",
    "status": "processing",
    "progress": 54,
    "step": "正在智能分块",
    "error": null
  }
}
```

### 状态枚举建议

- `queued`
- `processing`
- `completed`
- `failed`

### 是否需要新增 API 层

需要新增。

当前项目没有独立任务模型，建议增加轻量任务状态缓存或任务表。

---

## 7.4 `DELETE /api/documents/{documentId}`

### 用途

删除文档及其关联资源。

### 页面依赖

- 文档管理

### 成功响应

```json
{
  "success": true,
  "message": "文档已删除",
  "data": {
    "document_id": "doc-1"
  }
}
```

### 删除行为要求

- 删除向量存储中的文档片段
- 删除数据库记录
- 删除本地文件
- 删除相关知识图谱缓存

### 后端映射

- `backend/database/crud.py:124` `delete_document`
- `backend/database/crud.py:211` `delete_kg_cache_by_document`
- `VectorStore.delete_document_chunks` 当前由页面直接调用

### 是否需要新增 API 层

需要。

删除应在 API 层封装为原子操作，不再由前端分多步触发。

---

## 8. 聊天域 API

## 8.1 `GET /api/chat/conversations`

### 用途

获取当前用户会话列表。

### 页面依赖

- 智能问答侧边栏

### 查询参数

- `active_only=true|false`

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "conversations": [
      {
        "id": "conv-1",
        "title": "贝叶斯公式怎么理解",
        "mode": "normal",
        "created_at": "2026-03-12T10:00:00Z",
        "updated_at": "2026-03-12T10:02:00Z",
        "is_active": true
      }
    ]
  }
}
```

### 后端映射

- `backend/database/crud.py:366` `get_user_conversations`

### 是否需要新增 API 层

只需要简单包装。

---

## 8.2 `POST /api/chat/conversations`

### 用途

创建新会话。

### 页面依赖

- 智能问答“新建对话”

### 请求体

```json
{
  "mode": "normal",
  "title": null
}
```

### 成功响应

```json
{
  "success": true,
  "message": "会话已创建",
  "data": {
    "conversation": {
      "id": "conv-1",
      "mode": "normal",
      "title": "对话 2026-03-12 10:00"
    }
  }
}
```

### 后端映射

- `backend/database/crud.py:354` `create_conversation`

---

## 8.3 `GET /api/chat/conversations/{conversationId}`

### 用途

获取单个会话详情及消息列表。

### 页面依赖

- 智能问答历史记录切换

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "conversation": {
      "id": "conv-1",
      "title": "贝叶斯公式怎么理解",
      "mode": "normal"
    },
    "messages": [
      {
        "role": "user",
        "content": "贝叶斯公式为什么总让我觉得绕？",
        "citations": null
      },
      {
        "role": "assistant",
        "content": "可以把它理解成……",
        "citations": []
      }
    ]
  }
}
```

### 后端映射

- `backend/database/crud.py:397` `get_conversation_messages`

### 是否需要新增 API 层

需要简单聚合 conversation + messages。

---

## 8.4 `POST /api/chat/message`

### 用途

发送一条消息并返回模型回答。

### 页面依赖

- 智能问答输入区

### 请求体

```json
{
  "conversation_id": "conv-1",
  "mode": "normal",
  "message": "贝叶斯公式为什么总让我觉得绕？",
  "document_ids": ["doc-1", "doc-2"],
  "preferences": {
    "answer_style": "教学讲解",
    "max_words": 350,
    "show_inline_citations": false,
    "enable_clarify_question": true
  }
}
```

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "assistant_message": {
      "role": "assistant",
      "content": "可以把它理解成……",
      "citations": [
        {
          "index": 1,
          "filename": "概率统计期中复习.pdf",
          "chunk_id": "chunk-1",
          "snippet": "……"
        }
      ]
    },
    "conversation": {
      "id": "conv-1",
      "updated_at": "2026-03-12T10:02:00Z"
    }
  }
}
```

### 处理要求

- 保存用户消息
- 调用问答链或苏格拉底引擎
- 保存助手消息
- 返回引用来源

### 后端映射

现有能力分散在：

- `backend/rag/chain.py`
- `backend/learning/socratic_engine.py`
- `backend/database/crud.py:374` `add_message`

### 是否需要新增 API 层

需要新增聚合接口。

这是聊天页最核心的接口。

---

## 8.5 `POST /api/chat/socratic-summary`

### 用途

生成苏格拉底对话学习总结。

### 页面依赖

- 智能问答侧边栏

### 请求体

```json
{
  "conversation_id": "conv-1"
}
```

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "summary": "你已经能解释先验概率，但还需要……"
  }
}
```

### 后端映射

- `backend/learning/socratic_engine.py:299` `get_summary`
- `backend/database/crud.py:397` `get_conversation_messages`

---

## 9. 测验域 API

## 9.1 `GET /api/quiz/statistics`

### 用途

获取测验统计。

### 页面依赖

- 测验练习左侧学习统计
- 仪表盘指标

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "total_answered": 146,
    "correct_count": 118,
    "accuracy": 0.81
  }
}
```

### 后端映射

- `backend/database/crud.py:536` `get_quiz_statistics`

---

## 9.2 `GET /api/quiz/topics`

### 用途

获取专项知识点统计与薄弱点信息。

### 页面依赖

- 测验练习智能专项选择器

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "topics": [
      {
        "knowledge_point": "贝叶斯公式",
        "wrong_count": 3,
        "mastery_rate": 0.42,
        "attempts": 7,
        "correct_count": 3,
        "is_weak_point": true
      }
    ]
  }
}
```

### 后端映射

- `backend/database/crud.py:657` `get_topic_error_stats`

---

## 9.3 `GET /api/quiz/wrong-questions`

### 用途

获取错题本列表。

### 页面依赖

- 测验练习侧边栏错题本

### 查询参数

- `limit=5`

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "questions": [
      {
        "attempt_id": "attempt-1",
        "question_type": "single",
        "question": "检测为阳性时真正患病的概率需要用哪类公式推断？",
        "options": ["A. 全概率公式", "B. 贝叶斯公式"],
        "correct_answer": ["B"],
        "user_answer": ["A"],
        "explanation": "……",
        "knowledge_points": ["贝叶斯公式"],
        "answered_at": "2026-03-11T20:30:00Z"
      }
    ]
  }
}
```

### 后端映射

- `backend/database/crud.py:640` `get_recent_wrong_questions`

---

## 9.4 `GET /api/quiz/history`

### 用途

获取测验历史会话汇总。

### 页面依赖

- 测验练习侧边栏历史记录

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "sessions": [
      {
        "session_id": 0,
        "quiz_ids": ["attempt-1", "attempt-2"],
        "total_questions": 5,
        "correct_count": 4,
        "accuracy": 0.8,
        "answered_at": "2026-03-11T20:30:00Z"
      }
    ]
  }
}
```

### 后端映射

- `backend/database/crud.py:577` `get_quiz_session_history`

---

## 9.5 `POST /api/quiz/generate`

### 用途

生成一组测验题。

### 页面依赖

- 测验练习配置态

### 请求体

```json
{
  "document_ids": ["doc-1", "doc-2"],
  "num_questions": 5,
  "question_type": "mixed",
  "difficulty": "medium",
  "knowledge_points": ["贝叶斯公式"]
}
```

### 成功响应

```json
{
  "success": true,
  "message": "测验已生成",
  "data": {
    "quiz": [
      {
        "attempt_id": "attempt-1",
        "question_type": "single",
        "question": "……",
        "options": ["A...", "B..."],
        "knowledge_points": ["贝叶斯公式"],
        "difficulty": "medium"
      }
    ]
  }
}
```

### 行为要求

- 调用 `generate_quiz`
- 将生成题目写入数据库，形成 `QuizAttempt`
- 返回带 `attempt_id` 的前端可答题对象

### 后端映射

- `backend/learning/quiz_generator.py:95` `generate_quiz`
- `backend/database/crud.py:470` `create_quiz_attempt`

### 是否需要新增 API 层

需要新增聚合接口。

---

## 9.6 `POST /api/quiz/submit`

### 用途

提交整组测验答案。

### 页面依赖

- 测验练习答题态

### 请求体

```json
{
  "answers": [
    {
      "attempt_id": "attempt-1",
      "user_answer": ["B"]
    }
  ]
}
```

### 成功响应

```json
{
  "success": true,
  "message": "提交成功",
  "data": {
    "results": [
      {
        "attempt_id": "attempt-1",
        "is_correct": true,
        "correct_answer": ["B"],
        "explanation": "……",
        "knowledge_points": ["贝叶斯公式"]
      }
    ],
    "summary": {
      "total": 5,
      "correct_count": 4,
      "accuracy": 0.8
    }
  }
}
```

### 行为要求

- 逐题提交答案
- 更新知识点掌握状态
- 返回每题结果与整组总结

### 后端映射

- `backend/database/crud.py` 中 `submit_quiz_answer`
- `backend/database/crud.py:433` `update_knowledge_state`
- 或 `backend/learning/knowledge_tracker.py:84` `update_knowledge_state`

### 是否需要新增 API 层

需要。

当前没有“批量提交整组答案”的单一入口。

---

## 9.7 `POST /api/quiz/wrong-questions/{attemptId}/retry`

### 用途

错题重做并更新题目状态。

### 页面依赖

- 测验练习错题弹窗

### 请求体

```json
{
  "user_answer": ["B"]
}
```

### 成功响应

```json
{
  "success": true,
  "message": "错题已更新",
  "data": {
    "attempt_id": "attempt-1",
    "is_correct": true,
    "correct_answer": ["B"]
  }
}
```

### 后端映射

- `backend/database/crud.py:731` `mark_question_solved`

---

## 10. 知识图谱域 API

## 10.1 `POST /api/graph/build`

### 用途

构建单文档或全部文档知识图谱。

### 页面依赖

- 知识图谱页左侧构图按钮

### 请求体

```json
{
  "scope": "all_documents",
  "document_id": null,
  "document_ids": ["doc-1", "doc-2"],
  "multi_doc_strategy": "per_doc",
  "align_entities": true
}
```

### 成功响应

```json
{
  "success": true,
  "message": "图谱构建完成",
  "data": {
    "graph_key": "graph-user-1-all",
    "entity_count": 36,
    "relation_count": 52
  }
}
```

### 后端映射

- `backend/learning/kg_builder.py:1381` `build_from_document`
- `backend/learning/kg_builder.py:1600` `build_from_documents`
- `backend/database/crud.py:151` `upsert_kg_cache`

### 是否需要新增 API 层

需要。

建议也支持异步化；如果先做同步版，则至少要超时保护与清晰错误返回。

---

## 10.2 `GET /api/graph/current`

### 用途

获取最近一次构建的图谱结果，或按 graph_key 拉取缓存图谱。

### 页面依赖

- 知识图谱主画布

### 查询参数

- `graph_key`

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "graph_key": "graph-user-1-all",
    "scope": "all_documents",
    "entities": [],
    "relations": [],
    "meta": {
      "entity_count": 36,
      "relation_count": 52
    }
  }
}
```

### 后端映射

- `backend/database/crud.py:137` `get_kg_cache`

### 是否需要新增 API 层

需要。

需要把缓存记录转换为前端可消费图结构。

---

## 10.3 `GET /api/graph/search`

### 用途

按关键词搜索实体。

### 页面依赖

- 知识图谱页搜索框

### 查询参数

- `graph_key`
- `query`
- `top_k=5`

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "results": [
      {
        "id": "bayes_formula",
        "name": "贝叶斯公式",
        "type": "formula",
        "description": "……"
      }
    ]
  }
}
```

### 后端映射

- `backend/learning/kg_builder.py:1970` `search_entities`

---

## 10.4 `GET /api/graph/entities/{entityId}`

### 用途

获取单个实体详情及邻居信息。

### 页面依赖

- 图谱右侧实体详情面板

### 查询参数

- `graph_key`
- `depth=1`

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "entity": {
      "id": "bayes_formula",
      "name": "贝叶斯公式",
      "type": "formula",
      "description": "……",
      "document_ids": ["doc-1"]
    },
    "neighbors": [
      {
        "id": "posterior_probability",
        "name": "后验概率",
        "type": "concept"
      }
    ]
  }
}
```

### 后端映射

- `backend/learning/kg_builder.py:1921` `get_entity_neighbors`

---

## 11. 设置域 API

## 11.1 `GET /api/settings/user`

### 用途

获取当前用户信息。

### 页面依赖

- 设置页 用户设置 tab

### 后端映射

- `backend/auth/auth_service.py:170` `get_user_info`

### 响应

返回 `User DTO`

---

## 11.2 `POST /api/settings/password`

### 用途

修改密码。

### 页面依赖

- 设置页 用户设置 tab

### 请求体

```json
{
  "old_password": "123456",
  "new_password": "654321",
  "confirm_password": "654321"
}
```

### 后端映射

- `backend/auth/auth_service.py:131` `change_password`

---

## 11.3 `GET /api/settings/model-preferences`

### 用途

获取当前用户按模块的模型偏好。

### 页面依赖

- 设置页 模型选择 tab

### 后端映射

- `backend/database/crud.py:237` `get_user_model_preferences`

### 成功响应

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "preferences": {
      "chat": {
        "provider": "google",
        "model": "gemini-2.5-flash",
        "api_base": null,
        "temperature": 0.3
      }
    }
  }
}
```

---

## 11.4 `POST /api/settings/model-preferences`

### 用途

保存指定模块的模型偏好。

### 页面依赖

- 设置页 模型选择 tab

### 请求体

```json
{
  "module": "chat",
  "provider": "google",
  "model": "gemini-2.5-flash",
  "api_base": null,
  "temperature": 0.3
}
```

### 后端映射

- `backend/database/crud.py:275` `upsert_user_model_preference`

---

## 11.5 `GET /api/settings/system-summary`

### 用途

为设置页提供系统配置摘要与数据统计。

### 页面依赖

- 设置页 API配置
- 设置页 RAG参数
- 设置页 数据管理

### 响应建议

```json
{
  "success": true,
  "message": "ok",
  "data": {
    "api_status": {
      "google_api": true,
      "llama_parse": false,
      "siliconflow": true,
      "antigravity": true
    },
    "rag_params": {
      "chunk_size": 600,
      "chunk_overlap": 80,
      "top_k_retrieval": 8,
      "rerank_top_k": 4,
      "llm_model": "gemini-2.5-pro",
      "embedding_model": "gemini-embedding-001"
    },
    "data_stats": {
      "document_count": 12,
      "total_file_size": 18600000,
      "chunk_count": 382
    }
  }
}
```

### 后端映射

部分可复用：

- `backend/config.py` 中配置值
- `get_user_documents`
- `get_document_chunks`

### 是否需要新增 API 层

需要新增聚合接口。

---

## 11.6 `POST /api/settings/data/clear`

### 用途

清空当前用户全部文档及相关知识数据。

### 页面依赖

- 设置页 数据管理 tab

### 请求体

```json
{
  "confirm": true
}
```

### 行为要求

- 删除用户全部文档
- 删除切片
- 删除向量数据
- 删除相关图谱缓存
- 删除未完成测验缓存（建议）

### 是否需要新增 API 层

需要新增。

当前代码没有“清空当前用户全部数据”的封装接口。

---

## 12. 页面依赖关系详表

## 12.1 主页

- 未登录态
  - `POST /api/auth/login`
  - `POST /api/auth/register`
  - `GET /api/auth/session`
- 仪表盘
  - `GET /api/dashboard/summary`

## 12.2 智能问答

- 首屏加载
  - `GET /api/documents?status=completed`
  - `GET /api/chat/conversations`
- 切换历史会话
  - `GET /api/chat/conversations/{id}`
- 新建会话
  - `POST /api/chat/conversations`
- 发送消息
  - `POST /api/chat/message`
- 生成总结
  - `POST /api/chat/socratic-summary`

## 12.3 文档管理

- 页面加载
  - `GET /api/documents`
- 上传文档
  - `POST /api/documents/upload`
- 轮询进度
  - `GET /api/documents/tasks/{taskId}`
- 删除文档
  - `DELETE /api/documents/{id}`

## 12.4 测验练习

- 首屏加载
  - `GET /api/quiz/statistics`
  - `GET /api/quiz/topics`
  - `GET /api/quiz/wrong-questions`
  - `GET /api/quiz/history`
- 生成测验
  - `POST /api/quiz/generate`
- 提交答案
  - `POST /api/quiz/submit`
- 错题重做
  - `POST /api/quiz/wrong-questions/{id}/retry`

## 12.5 知识图谱

- 首屏加载
  - `GET /api/documents?status=completed`
- 构建图谱
  - `POST /api/graph/build`
- 图谱展示
  - `GET /api/graph/current`
- 搜索实体
  - `GET /api/graph/search`
- 查看实体详情
  - `GET /api/graph/entities/{id}`

## 12.6 设置

- 用户信息
  - `GET /api/settings/user`
- 修改密码
  - `POST /api/settings/password`
- 模型偏好
  - `GET /api/settings/model-preferences`
  - `POST /api/settings/model-preferences`
- 系统摘要
  - `GET /api/settings/system-summary`
- 清空数据
  - `POST /api/settings/data/clear`

---

## 13. 现有后端可直接复用清单

## 13.1 可直接复用的底层方法

- 用户
  - `create_user`
  - `get_user_by_username`
  - `get_user_by_id`
  - `update_user_login`
- 文档
  - `create_document`
  - `get_user_documents`
  - `get_document_by_id`
  - `update_document_status`
  - `delete_document`
  - `create_chunks`
- 会话
  - `create_conversation`
  - `get_user_conversations`
  - `add_message`
  - `get_conversation_messages`
- 测验
  - `create_quiz_attempt`
  - `submit_quiz_answer`
  - `get_quiz_statistics`
  - `get_recent_wrong_questions`
  - `get_topic_error_stats`
  - `mark_question_solved`
  - `get_quiz_session_history`
- 图谱
  - `build_from_document`
  - `build_from_documents`
  - `search_entities`
  - `get_entity_neighbors`
  - `get_kg_cache`
  - `upsert_kg_cache`
- 设置
  - `get_user_info`
  - `change_password`
  - `get_user_model_preferences`
  - `upsert_user_model_preference`

---

## 14. 需要新增 API 聚合层的接口

以下接口不能只靠暴露单个 CRUD 方法完成，必须新增 API 聚合层：

- `GET /api/dashboard/summary`
- `POST /api/documents/upload`
- `GET /api/documents/tasks/{taskId}`
- `DELETE /api/documents/{id}`
- `POST /api/chat/message`
- `POST /api/chat/socratic-summary`
- `POST /api/quiz/generate`
- `POST /api/quiz/submit`
- `POST /api/graph/build`
- `GET /api/graph/current`
- `GET /api/settings/system-summary`
- `POST /api/settings/data/clear`

---

## 15. 第一阶段实施优先级

建议按以下优先级落接口：

### P0

- `POST /api/auth/login`
- `POST /api/auth/register`
- `GET /api/auth/session`
- `GET /api/dashboard/summary`
- `GET /api/documents`
- `POST /api/documents/upload`
- `DELETE /api/documents/{id}`

### P1

- `GET /api/chat/conversations`
- `GET /api/chat/conversations/{id}`
- `POST /api/chat/conversations`
- `POST /api/chat/message`

### P2

- `GET /api/quiz/statistics`
- `GET /api/quiz/topics`
- `GET /api/quiz/wrong-questions`
- `GET /api/quiz/history`
- `POST /api/quiz/generate`
- `POST /api/quiz/submit`

### P3

- `POST /api/graph/build`
- `GET /api/graph/current`
- `GET /api/graph/search`
- `GET /api/graph/entities/{id}`

### P4

- 设置域全部接口

---

## 16. 风险与注意事项

### 16.1 文档上传与图谱构建的长任务问题

这两类接口不能简单理解成“提交一次请求马上拿结果”。需要尽早决定：

- 任务轮询
- 后台任务队列
- 超时策略

### 16.2 聊天接口可能需要流式响应

当前清单先按普通 JSON 接口定义，但后续如果要提升体验，建议为聊天补充：

- `text/event-stream` 或 WebSocket

### 16.3 设置页中的系统级配置权限

当前 Streamlit 可直接读本地 `.env`。前后端分离后，需要明确：

- 前端是否允许直接修改系统配置
- 是否只展示状态，不允许在线编辑

### 16.4 图谱缓存与当前图谱读取策略

前端要展示“当前图谱”，后端就必须定义：

- 最近一次构建图谱如何标识
- `graph_key` 如何生成和持久化
- 图谱缓存失效条件

---

## 17. 结论

这份 API 清单已经可以作为后续接口实施的基础输入。

下一步最合理的是继续输出两份配套材料中的至少一份：

1. `API 字段字典`
   - 每个字段的类型、是否必填、取值范围、枚举定义

2. `接口实施顺序与后端改造任务拆解`
   - 每个接口对应新增哪些文件、复用哪些服务、还缺哪些聚合层

