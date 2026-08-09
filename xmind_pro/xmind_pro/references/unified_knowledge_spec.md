# 统一知识库规范 (Unified Knowledge Spec)

> xmind_pro v1.4 核心规范。适用于所有课程：Python / Docker / Linux / Redis /
> MySQL / LangChain / Dify / Agent / RAG / MCP / FastAPI … 整套知识体系保持
> 统一结构、统一标签、统一配色，复习时一目了然。

---

## 1. 规范宗旨

不再每门课用不同风格，而是建立一套跨课程通用的思维导图规范：

- **结构统一**：每个知识点都按相同子结构展开
- **标签统一**：学习优先级用固定 emoji + marker 表达
- **配色统一**：层级用固定颜色区分
- **对比统一**：易混淆概念成对呈现

---

## 2. 结构总览

```
📘 一级（模块 / 课程章节）         ← 蓝色，module()
    │
    ├── 📗 二级（知识点）           ← 绿色，knowledge()
    │      │
    │      ├── 📙 作用（是什么）
    │      ├── 📙 原理（为什么）
    │      ├── 📙 流程（怎么做）
    │      ├── 📙 优缺点
    │      ├── 📙 使用场景
    │      └── 📙 面试重点 ⭐⭐⭐
    │
    └── 📗 相关知识
```

**通用技术主题展开模板**（每个主题统一展开）：

> 概念 → 原理 → 流程 → 常用命令/API → 示例 → 易混淆 → 面试重点 → 企业实践 → 总结

---

## 3. 配色体系

| 层级 | 颜色 | 含义 | fill 值 | 便捷函数 |
|------|------|------|---------|----------|
| 📘 一级模块 | 蓝 | 课程章节 / 大模块 | `#415DDD` | `module()` |
| 📗 二级知识点 | 浅绿 | 具体知识点 | `#E8F5E9` | `knowledge()` |
| ⚫ 具体内容 | 深灰 | 概念 / 细节 | `#333333` | `T()` 默认 |
| ⚠️ 易踩坑 | 红 | 陷阱 / 易错 | `#FFCDD2` | `T(fill=COLOR_SCHEME["warning"])` |
| 高亮 | 橙 | 重点强调 | `#FFE0B2` | `T(fill=COLOR_SCHEME["highlight"])` |

---

## 4. 学习标签体系

用 `K(title, label="...")` 一键生成：自动在标题前追加 emoji，并附对应 marker。

| 标签 (label) | emoji | marker | 含义 |
|---------------|-------|--------|------|
| `必学` | ⭐⭐⭐⭐⭐ | priority-1 | 核心必学，必须掌握 |
| `面试重点` | ⭐⭐⭐⭐ | priority-2 | 面试高频考点 |
| `掌握` | ⭐⭐⭐ | priority-3 | 重要，需熟练 |
| `了解` | ⭐⭐ | priority-4 | 了解即可 |
| `企业高频` | 🔥 | flag-red | 企业非常常见 |
| `动手编码` | 💻 | symbol-check | 一定会写代码 |
| `易踩坑` | ⚠️ | flag-orange | 容易出错 |
| `易混淆` | 🔍 | symbol-question | 易混淆知识点 |
| `面试常问` | 📌 | priority-2 | 面试常问 |

---

## 5. 易混淆对比模式

把易混淆概念成对放置，比四个独立节点更易理解。

| 对比对 | 处理方式 |
|--------|----------|
| Workflow vs Agent | 跨分支 → `confuse_rel(a, b)`；相邻兄弟 → `Boundary` |
| Prompt vs System Prompt | 同上 |
| Embedding vs ReRank | 同上 |
| Vector Database vs Knowledge Base | 同上 |

**原则**：
- 相邻兄弟节点 → `Boundary(parent, start, end)` 框住
- 跨分支 → `confuse_rel(a, b, note)` 或 `Relationship(a, b, "🔍 易混淆")`

---

## 6. 便捷函数

```python
from build_xmind import (module, knowledge, K, confuse_rel,
                         COLOR_SCHEME, STUDY_LABELS,
                         KNOWLEDGE_TEMPLATE, STUDY_TEMPLATE)

module("低代码平台", [T("Coze"), T("Dify")])     # 📘 蓝色一级模块
knowledge("Workflow", template=True)              # 📗 绿色知识点 + 标准子结构
K("Workflow", label="必学")                        # ⭐⭐⭐⭐⭐ + marker
K("ReRank", label="企业高频")                      # 🔥 + marker
confuse_rel(a, b, "编排 vs 自主")                  # 🔍 易混淆关系线
```

---

## 7. 各课程套用建议

所有课程都按"📘 模块 → 📗 知识点 → 📙 标准子结构"展开，顶层模块按下表划分：

| 课程 | 建议顶层模块（📘 一级） |
|------|--------------------------|
| Python | 基础语法 / 数据结构 / 函数 / 面向对象 / 并发(threading·multiprocessing·asyncio) / 文件操作 / 异常处理 |
| Docker | 镜像 / 容器 / Dockerfile / 网络 / 数据卷 / Compose / 最佳实践 |
| Linux | 文件管理 / 文本处理 / 进程管理 / 权限 / 网络 / Shell 脚本 |
| MySQL | SQL 基础 / JOIN / 数据类型 / 索引 / 事务 / 性能优化 |
| Dify | Workflow / Chatflow / Agent / Knowledge / HTTP / Code Node / 企业部署 |
| Agent | Agent 组成(LLM·Memory·Planning·Tool·Action) / Workflow vs Agent / MCP / Function Calling |
| RAG | 工作流程(文档·Chunk·Embedding·Vector·Recall·ReRank·LLM) / Chunk 策略 / 向量库 / 检索方式 |
| MCP | 架构 / Client / Server / Tool / Resource / Prompt / vs Function Calling |
| FastAPI | 路由 / 请求响应 / 依赖注入 / 中间件 / 异步 / 部署 |

> 注：RAG 的 Embedding/Vector/Recall/ReRank 本就是一个流程，统一挂在"工作流程"
> 下，不要拆成独立顶级节点；Agent 的 LLM/Memory/Planning/Tool/Action 同理挂在
> "Agent 组成"下。

---

## 8. 完整生成流程

1. **确定一级模块**：用 `module()` 创建蓝色课程章节
2. **展开知识点**：用 `knowledge(template=True)` 自动挂标准子结构，或自定义
3. **标注学习标签**：关键节点用 `K(label="...")` 标注优先级
4. **标记易混淆**：跨分支用 `confuse_rel()`，相邻兄弟用 `Boundary()`
5. **组装并生成**：中心主题 + 模块，`generate(theme="classic")`

```python
root = T("课程名", [module("模块1", [...]), module("模块2", [...])],
         structure_class=CLOCKWISE)
generate(root, output_path="course.xmind", theme="classic")
```

---

## 9. 规范自检清单

生成前对照检查：

- [ ] 一级模块是否都用 `module()`（蓝色）？
- [ ] 二级知识点是否都用 `knowledge()`（绿色）？
- [ ] 关键节点是否用 `K(label=...)` 标注了学习优先级？
- [ ] 易混淆概念是否成对呈现（关系线或 Boundary）？
- [ ] 流程类知识（如 RAG 流程）是否挂在统一的"工作流程"下？
- [ ] 深度是否 ≤4-5 层？顶层模块 4-8 个？
