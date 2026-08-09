---
name: xmind_pro
version: "1.4"
summary: "Generate .xmind files with relationships, markers, notes, images, themes, multi-sheet support, deep validation, and a Unified Knowledge Spec for consistent course notes. Backward-compatible superset of xmind-generator v3."
read_when:
  - User asks to create a mind map / XMind with cross-branch connections
  - User needs markers, hyperlinks, notes, labels, or images on nodes
  - User needs multiple sheets or custom themes in one .xmind file
  - User wants validated generation that catches structural errors before opening
  - User is building a unified knowledge system across courses (Python/Docker/MySQL/Dify/Agent/RAG/MCP/FastAPI …) and wants consistent structure, labels, and colors
---

# XMind Pro (v1.4 — P0 + P1 + P2 + Unified Knowledge Spec)

## Overview

Generate valid `.xmind` files (XMind Zen format, opens in XMind 2020+) from
structured topic outlines — with full styling **plus** the capabilities the
base skill lacks:

**P0 (core gaps):**
- **Cross-branch relationship lines** — connect any two nodes, not just parent→child
- **Node metadata** — markers (icons), hyperlinks, notes, labels
- **Markers constants** — 40+ icon IDs for IDE autocompletion

**P1 (reliability & multi-sheet):**
- **Multi-sheet files** — one .xmind with several tabs
- **Summary nodes** — group siblings under a floating summary; format
  verified against XMind official schema (children.summary, not detached)
- **Deep validation** — duplicate IDs, Boundary/Summary overflow, dangling
  relationships, self-loop, sheet id collision — all with locatable paths
- **ValidationError** exception replaces silent assertion

**P2 (polish):**
- **Theme system** — 4 built-in themes (classic / dark / colorful / minimal)
- **Image nodes** — embed local images into the .xmind (PNG/JPG/GIF/SVG/BMP/WEBP)

It is a **backward-compatible superset** of `xmind-generator` v3. Any existing
script using `T / Rich / Boundary / generate` works unchanged — just repoint
the import path. New features are opt-in via optional parameters or new
functions; nothing old breaks.

## When to Use

Trigger when the user requests any of:
- "生成思维导图" / "make a mind map" / "create XMind"
- "整理成 XMind" / "导出为 xmind"
- A knowledge structure that has **cross-branch links** — key differentiator
- A multi-tab map (overview + detail sheets in one file)
- A map that needs **images** on nodes (architecture diagrams, screenshots)
- A map that needs a **specific visual theme** (dark mode, colorful, minimal)

If the structure is a pure tree with no cross-links/images/themes, the base
skill suffices; use this one when the extra capabilities matter.

## Core Workflow

### Step 1 — Clarify the outline

Before writing any code, understand the structure:

**Classify the knowledge type first:**
- **分类法 (Taxonomic)**: parallel concepts to describe — flat parallel branches
- **决策法 (Decision Framework)**: items form a choice matrix — lead with the
  decision map, then drill into options
- **流程法 (Procedural)**: sequential steps — structure as a chain, not a fan

**Critical anti-pattern**: Applying a uniform template (e.g. 诊断→现象→处方
→流程→本质) to every branch of a decision framework. This flattens a choice
matrix into parallel islands, burying the logic that connects the options.
For decision frameworks, **build the mapping first, then expand each option**
— the mapping logic is the scaffolding of the entire map.

**Then ask the usual questions:**
- Central topic, top-level branches, depth (≤4-5 levels)
- Do branches share a template? (作用→场景→知识点→案例)
- Additionally ask the xmind_pro-specific questions:
  - Are there **cross-branch connections**? (→ use Relationship)
  - Should any node carry a **status/priority icon**? (→ use markers)
  - Does any node need a **note, link, or image**? (→ notes/hyperlink/image)
  - Is this **one map or several related maps**? (→ multi-sheet)
  - Does the user want a **specific visual style**? (→ theme)

### Step 2 — Build and generate

```python
import sys
sys.path.insert(0, r"C:\Users\guozi\.workbuddy\skills\xmind_pro\scripts")
from build_xmind import (T, Rich, Boundary, Relationship, Summary,
                         Markers, build_sheet, generate, generate_multi,
                         CLOCKWISE, LOGIC_RIGHT)

# Build nodes, keep references for relationships
entry = T("入口端点", markers=[Markers.FLAG_RED, Markers.PRIORITY_1],
          notes="所有请求的第一站", image="logo.png")
health = T("健康检查", hyperlink="https://example.org/health")

root = T("服务架构", [
    T("接入层", [entry, health], structure_class=CLOCKWISE),
    T("业务层", [T("订单服务"), T("用户服务")], structure_class=CLOCKWISE),
    T("数据层", [T("主库"), T("只读副本")]),
], structure_class=CLOCKWISE)

# Cross-branch link: 健康检查 ←→ 主库 (跨三层分支)
db_node = root["children"]["attached"][2]["children"]["attached"][0]
generate(root, output_path="arch.xmind",
         sheet_title="服务架构",
         relationships=[Relationship(health, db_node, "探活读写")],
         theme="dark")
```

Run with Python 3.10+. Output is verified structurally; deep validation runs
before writing and raises `ValidationError` on structural problems.

### Step 3 — Verify and present

The script prints per-sheet node counts, relationship counts, theme/image
counts, and a validation result. Present the file with `present_files`; the
user opens it by double-clicking in XMind.

## Available Helpers

| Helper | Purpose |
|--------|---------|
| `T(title, children, *, bold, fill, custom_width, position, structure_class, markers, hyperlink, notes, label, image)` | Styled topic node + metadata + image |
| `Rich(segments, children, *, ..., markers, hyperlink, notes, label, image)` | Topic with partial-text bold + metadata + image |
| `Boundary(parent_node, start_idx, end_idx)` | Visual boundary grouping siblings |
| `Summary(parent_node, start_idx, end_idx, title)` | Floating summary node over a sibling range (P1) |
| `Relationship(node_a, node_b, title, *, style)` | Cross-branch connection line (P0) |
| `Markers` | Constants object of 40+ common XMind marker IDs |
| `THEMES` / `THEME_NAMES` | 4 built-in theme presets + name list (P2) |
| `build_sheet(sheet_id, title, root_topic, *, relationships, theme)` | Build a complete sheet |
| `generate(root_topic, output_path, sheet_title, sheet_id, relationships, theme, verbose)` | Single-sheet entry point |
| `generate_multi(sheets, output_path, verbose)` | Multi-sheet entry point (P1) |
| `ValidationError` | Raised when deep validation fails |
| `CLOCKWISE` / `LOGIC_RIGHT` / `LOGIC_LEFT` | Layout class constants |
| `module(title, children, **kwargs)` | 📘 一级模块节点（蓝色，课程章节）— v1.4 |
| `knowledge(title, children, *, template, **kwargs)` | 📗 二级知识点节点（绿色），`template=True` 自动挂标准子结构 — v1.4 |
| `K(title, label, **kwargs)` | 带学习标签的节点（自动 emoji + marker）— v1.4 |
| `confuse_rel(a, b, note)` | 易混淆概念关系线（"🔍 易混淆"）— v1.4 |
| `STUDY_LABELS` / `STUDY_LABEL_NAMES` | 9 个学习标签常量 — v1.4 |
| `COLOR_SCHEME` | 统一配色（蓝/绿/黑/红/橙）— v1.4 |
| `KNOWLEDGE_TEMPLATE` / `STUDY_TEMPLATE` | 统一结构模板 — v1.4 |

## API Reference

### T() — Styled Topic + Metadata + Image

```python
# v3 params (unchanged)
T("Hello")
T("重要概念", bold=True)
T("致命陷阱", bold=True, fill="#FFCDD2")
T("长文本...", custom_width=300)
T("浮动注释", position=(500, -300))
T("分支", structure_class=CLOCKWISE)

# P0 params
T("入口", markers=[Markers.FLAG_RED, Markers.PRIORITY_1])     # 状态/优先级图标
T("文档", hyperlink="https://example.org")                    # 超链接
T("关键点", notes="这里展开讲三个子要点...")                   # 备注（XMind 备注栏）
T("重点", label="需复习")                                       # 附加标签

# P2 param — image
T("架构图", image="diagram.png")                               # 本地图片嵌入 .xmind
```

`image` accepts a local file path (PNG/JPG/GIF/SVG/BMP/WEBP). The image is
read at generation time and embedded into the .xmind's `resources/` directory.
The path must point to an existing file — validation catches missing files.

### Rich() — Partial Bold + Metadata + Image

Same params as `T()`:

```python
Rich([
    ("作用: ", True),
    ("服务入口点", False),
], markers=[Markers.PRIORITY_2], notes="标注优先级", image="icon.png")
```

### Relationship() — Cross-Branch Connection (P0)

```python
a = T("概念A")
b = T("概念B")
root = T("根", [a, b])

generate(root, relationships=[Relationship(a, b, "互为反例")])
Relationship(a, b, "弱关联", style=Relationship.STYLE_DASH)
```

Relationships live at the **sheet level**. Both endpoints must be nodes *in the
same sheet* — the validator rejects dangling references and self-loops.

### Summary() — Floating Summary Node (P1)

```python
branch = T("核心知识点", [
    T("类型校验"), T("路径验证"), T("路由顺序"), T("SEO友好"),
])
Summary(branch, 0, 2, "前三个是必考点")  # 概括第 0-2 个子节点
```

### Theme — Built-in Presets (P2)

```python
# Via generate()
generate(root, output_path="out.xmind", theme="dark")

# Via build_sheet() (for multi-sheet)
s1 = build_sheet("s1", "总览", root1, theme="classic")
s2 = build_sheet("s2", "细节", root2, theme="dark")
generate_multi([s1, s2], output_path="multi.xmind")
```

Four built-in themes:

| Theme | Map bg | Central topic | Main topic | Best for |
|-------|--------|---------------|------------|----------|
| `classic` | white | blue filled | light gray filled | 默认通用场景 |
| `dark` | #1E1E1E | purple filled | dark purple | 夜间/深色偏好 |
| `colorful` | white | coral filled | amber filled | 教学/演示，视觉区分强 |
| `minimal` | white | white + thin border | white, no fill | 极简文档/打印 |

When theme is set, a `theme.json` is written to the .xmind and each sheet
references it. Different sheets can use different themes. No theme (default)
means XMind applies its own default styling.

### Markers — Common Icon IDs

```python
from build_xmind import Markers
T("紧急", markers=[Markers.FLAG_RED, Markers.PRIORITY_1])
T("已完成", markers=[Markers.SYMBOL_CHECK])
T("存疑", markers=[Markers.SYMBOL_QUESTION])
```

Full list in `Markers.all()`: flags (7 colors), priority (1-9), stars (6),
smileys (4), people (5), arrows (4), symbols (question/exclamation/check/no).

### build_sheet() — With Relationships + Theme

```python
sheet = build_sheet("sheet_001", "服务架构", root,
                    relationships=[Relationship(a, b, "探活")],
                    theme="dark")
```

### generate_multi() — Multi-Sheet (P1) + per-sheet theme (P2)

```python
s1 = build_sheet("overview", "总览", T("系统", [T("前端")]), theme="classic")
s2 = build_sheet("detail", "细节", T("后端", [T("API")]), theme="dark")
generate_multi([s1, s2], output_path="multi.xmind")
# First sheet becomes the active tab on open
```

## 统一知识库规范 (Unified Knowledge Spec)

适用于所有课程（Python / Docker / Linux / Redis / MySQL / LangChain /
Dify / Agent / RAG / MCP / FastAPI …）的统一思维导图规范。整套知识体系
保持一致结构，复习时一目了然。**这是 v1.4 的核心新增；生成课程笔记类
思维导图时默认套用此规范。**

### 规范总览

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

通用技术主题展开模板（每个主题统一展开）：
> 概念 → 原理 → 流程 → 常用命令/API → 示例 → 易混淆 → 面试重点 → 企业实践 → 总结

### 配色体系

| 层级 | 颜色 | 含义 | fill 值 | 便捷函数 |
|------|------|------|---------|----------|
| 📘 一级模块 | 蓝 | 课程章节 / 大模块 | `#415DDD` | `module()` |
| 📗 二级知识点 | 浅绿 | 具体知识点 | `#E8F5E9` | `knowledge()` |
| ⚫ 具体内容 | 深灰 | 概念 / 细节 | `#333333` | `T()` 默认 |
| ⚠️ 易踩坑 | 红 | 陷阱 / 易错 | `#FFCDD2` | `T(fill=COLOR_SCHEME["warning"])` |
| 高亮 | 橙 | 重点强调 | `#FFE0B2` | `T(fill=COLOR_SCHEME["highlight"])` |

### 学习标签体系

用 `K(title, label="...")` 一键生成带标签节点：自动在标题前追加 emoji，
并附对应 marker。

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

### 易混淆对比模式

把易混淆概念成对放置，比四个独立节点更易理解：

| 对比对 | 处理方式 |
|--------|----------|
| Workflow vs Agent | 跨分支 → `confuse_rel(a, b)`；相邻兄弟 → `Boundary` |
| Prompt vs System Prompt | 同上 |
| Embedding vs ReRank | 同上 |
| Vector Database vs Knowledge Base | 同上 |

**原则**：相邻兄弟节点用 `Boundary()` 框住；跨分支用
`Relationship(..., "🔍 易混淆")` 或 `confuse_rel(a, b)`。

### 便捷函数 API

```python
from build_xmind import (module, knowledge, K, confuse_rel,
                         COLOR_SCHEME, STUDY_LABELS,
                         KNOWLEDGE_TEMPLATE, STUDY_TEMPLATE)

# 📘 一级模块（蓝色 + 加粗）
module("低代码平台", [T("Coze"), T("Dify")])

# 📗 二级知识点（绿色），template=True 自动挂标准子结构
knowledge("Workflow", template=True)
# → Workflow 下自动生成：作用/原理/流程/优缺点/使用场景/面试重点

# 带学习标签的节点（自动 emoji + marker）
K("Workflow", label="必学")               # ⭐⭐⭐⭐⭐ Workflow
K("ReRank", label="企业高频")             # 🔥 ReRank
K("Chunk", label="易踩坑", notes="...")   # ⚠️ Chunk

# 易混淆关系线（跨分支）
rels = [confuse_rel(workflow_node, agent_node, "编排 vs 自主")]
```

### 统一规范示例：AI 应用开发

按本规范生成完整的 AI 应用开发知识体系（6 大模块 + 学习标签 + 易混淆对比）：

```python
import sys
sys.path.insert(0, r"C:\Users\guozi\.workbuddy\skills\xmind_pro\scripts")
from build_xmind import (T, K, module, knowledge, confuse_rel,
                         build_sheet, generate, CLOCKWISE, LOGIC_RIGHT,
                         COLOR_SCHEME)

# === ① 低代码平台 ===
coze = T("Coze", [T("定位"), K("优势", label="掌握"), T("缺点"),
                  T("适用场景"), T("企业应用")])
dify = T("Dify", [
    T("定位"),
    K("Workflow", label="必学", notes="可视化编排，Dify 核心能力"),
    T("Chatflow"), T("Agent"), T("Knowledge"),
    T("HTTP"), K("Code Node", label="动手编码"),
    T("企业部署"),
])
fastgpt = T("FastGPT", [T("定位"), T("优势"), T("场景")])
m1 = module("① 低代码平台", [coze, dify, fastgpt])

# === ② Prompt Engineering ===
m2 = module("② Prompt Engineering", [
    T("Prompt 基础"), T("Prompt 组成"), T("Few-shot"),
    K("Chain of Thought", label="面试重点"),
    T("Role Prompt"), T("Output Format"), T("Prompt 模板"),
    K("Prompt 优化技巧", label="必学"),
])

# === ③ RAG（重点：工作流程下挂 Embedding/Vector/Recall/ReRank，本就是一个流程）===
rag_flow = T("工作流程", [
    T("文档"), K("Chunk", label="易踩坑"),
    K("Embedding", label="面试重点"),
    K("Vector DB", label="面试重点"),
    T("Recall"), K("ReRank", label="企业高频"),
    T("LLM"),
])
m3 = module("③ RAG", [
    T("为什么需要RAG"), rag_flow, T("Chunk策略"),
    T("Embedding模型"), T("向量数据库"), T("检索方式"), T("优缺点"),
])

# === ④ Agent（重点：组成下挂 LLM/Memory/Planning/Tool/Action）===
agent_comp = T("Agent 组成", [
    T("LLM"), K("Memory", label="掌握"),
    K("Planning", label="掌握"), K("Tool", label="掌握"),
    K("Action", label="掌握"),
])
m4 = module("④ Agent", [
    T("Agent是什么"), agent_comp,
    K("Workflow 与 Agent 区别", label="易混淆"),
    T("MCP"), T("Function Calling"), T("企业应用"),
])

# === ⑤ MCP ===
m5 = module("⑤ MCP", [
    T("MCP是什么"), T("MCP架构"), T("Client"), T("Server"),
    T("Tool"), T("Resource"), T("Prompt"),
    K("与 Function Calling 区别", label="易混淆"),
])

# === ⑥ AI 应用开发流程（一条线，单独一块）===
flow = T("⑥ AI 应用开发流程", [
    T("需求分析 → Prompt → 知识库 → Workflow → Agent → "
      "工具调用 → API → 部署上线", custom_width=420)
], structure_class=LOGIC_RIGHT)

# 中心主题 + 6 大模块（放射状）
root = T("AI 应用开发", [m1, m2, m3, m4, m5, flow], structure_class=CLOCKWISE)

# 易混淆对比关系线（跨分支）
rels = [
    confuse_rel(dify["children"]["attached"][1],     # Dify → Workflow
                m4["children"]["attached"][1],        # Agent → Agent 组成
                "可视化编排 vs 自主决策"),
    confuse_rel(dify["children"]["attached"][4],     # Dify → Knowledge
                rag_flow["children"]["attached"][3],  # RAG → Vector DB
                "知识库 vs 向量库"),
]

generate(root, output_path="ai_app_dev.xmind",
         sheet_title="AI 应用开发知识体系",
         relationships=rels, theme="classic")
```

生成的思维导图一眼即可识别：蓝色一级模块、绿色知识点、⭐🔥💻⚠️🔍📌 标签
标注学习优先级、虚线连接易混淆概念。整个课程体系（Python/Docker/MySQL/
Dify/Agent/RAG/MCP/FastAPI…）都套用同一规范，复习特别舒服。

## Design Guidelines

### Layout — picking the default

The code default is **`LOGIC_RIGHT`** (right-logic tree). This is deliberate:
it stays readable even when branches are unbalanced or one branch is much
deeper than the others.

Use **`CLOCKWISE`** (radial) only when:
- You have 4-6 top-level branches
- Branches are roughly balanced in size
- The map is a knowledge overview meant to be visually engaging

For deeply nested or lopsided content, keep `LOGIC_RIGHT` — even on the root.
A common pattern: `CLOCKWISE` on the root for the top spread, then
`LOGIC_RIGHT` on dense inner branches.

### When to use Relationship

Relationships express **cross-branch logical links** — things a pure tree
cannot show. Use them when:
- Two concepts in different branches are each other's example/counter-example
- A node in one branch is the *cause* or *precondition* of a node elsewhere
- You want to highlight a non-obvious connection for teaching

Do **not** use relationships to repeat parent-child structure, or to link
everything to everything — the map becomes a hairball. One or two per sheet is
usually enough; more than five usually means the tree itself needs rethinking.

### When to use markers

Markers encode **status / priority / type** on a node — they're functional, not
decorative. Good uses: priority-1 for "must know", flag-red for "陷阱",
symbol-check for "已掌握", symbol-question for "存疑". Don't mix icon families
arbitrarily; pick one scheme per map (e.g. all priorities, or all flags).

### When to use themes (P2)

- **classic** — default choice; works for most knowledge maps
- **dark** — when the user prefers dark UI, or for evening reading
- **colorful** — teaching/presentations where visual differentiation matters
- **minimal** — when the map will be printed or embedded in a document

Theme applies to the whole sheet. If different sheets need different moods
(e.g. overview = colorful, reference = minimal), assign per-sheet.

### When to use images (P2)

Images add visual context that text cannot:
- Architecture diagrams on the root or a key branch
- Screenshots illustrating a UI concept
- Logos / icons that reinforce identity

Caveats:
- Images increase file size — use sparingly (1-3 per sheet)
- Recommended size: ≤500×500px; large images bloat the .xmind
- Supported formats: PNG, JPG, GIF, SVG, BMP, WEBP
- The image file must exist on the local filesystem at generation time

### Styling Strategy

Rules of thumb for when and how much to use each styling primitive:

- **Bold**: Apply to concept names, key conclusions, and category headers.
  Don't bold everything — it loses its meaning. One bold item per 3-4 nodes
  is a reasonable ratio.
- **Fill color**: Reserve for warnings/critical nodes (red-ish `#FFCDD2`) or
  highlighted summaries (coral/amber). Don't use fill as decoration — a
  colorful map without meaning is just noise.
- **Boundary**: Group 2-4 sibling nodes that form a sub-concept. Limit to
  1-2 boundaries per branch. Overusing boundaries makes the map look like a
  conspiracy-theory corkboard.
- **Custom width**: Set 200-400px for nodes with text longer than 30 chars.
  Rule of thumb: ~7px per CJK char; 60 chars needs ≥420px. Too narrow and
  text wraps into a tall thin column that's unreadable.
- **Free position** (`position=`): Only when auto-layout causes problematic
  overlap. XMind's auto-layout is good 95% of the time — don't fight it.
- **Markers**: Pick one scheme per map (priorities OR flags OR smileys).
  Mixing icon families creates visual chaos. Use `priority-1` for "must
  know", `flag-red` for "陷阱", `symbol-check` for "已掌握".

### Knowledge Map Templates

These are proven structures that work well across many domains. Use them as
starting points, not as rigid formulas — adapt to the content.

**Template A — 技术知识总结 (6-branch overview):**

```
Root Topic
├── 1.基础概念       → 定义 → 本质 → 对象体系 → 入口方法 → 对比辨析
├── 2.核心机制       → 原理拆解 → 类比理解 → 关键对象
├── 3.进阶用法       → 分类 → 对比 → 超时/取消控制 → 案例
├── 4.实战场景       → 核心认知 → 工具选型 → 生态对照 → 原则
├── 5.陷阱与最佳实践  → 致命陷阱(5个) → 最佳实践(5-7条)
└── 6.性能与学习路径  → 性能数据 → 学习路径 → 一句话总结
```

Best for: comprehensive technical topic overviews (frameworks, protocols,
language features). The progression from basics to practice creates a natural
learning arc.

**Template B — API/框架参数 (parallel branches):**

```
Root Topic
├── 1.参数类型A   → 作用 → 实际场景 → 核心知识点 → 案例
├── 2.参数类型B   → 作用 → 实际场景 → 核心知识点 → 案例
├── 3.参数类型C   → 作用 → 实际场景 → 核心知识点 → 案例
├── ...
└── 应用实践      → 黄金法则 → 选择决策树
```

Best for: API parameter types, design pattern catalogs, tool comparisons.
Each branch follows the same internal template. Add a "应用实践" branch at
the end to synthesize into actionable rules. After branching out, use a
convergent ending that ties back to a decision framework.

**Template C — 决策框架 (map first, drill later):**

```
Root Topic
├── 前置：先诊断问题
│   ├── 维度1：缺什么？（知识 vs 能力）
│   └── 维度2：走什么路线？（不改权重 vs 改权重）
├── 方案映射（2×2 或决策树）
│   ├── 左上象限：场景A → 方案1
│   ├── 右上象限：场景B → 方案2
│   ├── 左下象限：场景C → 方案3
│   └── 右下象限：场景D → 方案4
├── 方案1 详解（按需展开）
│   ├── 什么时候选：具体诊断信号
│   ├── 怎么做：核心做法
│   └── 成本与代价
├── 方案2 详解（结构可以差异化，不必机械统一）
├── ...
└── 总结：成本/门槛对比
```

Best for: "X vs Y 怎么选", "四种方案的决策矩阵", any choice involving
multiple options with trade-offs. **Key principle**: build the mapping logic
at the top, not buried in a summary appendix. The mapping is the scaffolding —
everything else hangs off it.

### Structure & content

- Max depth 4-5 levels; 4-8 top-level branches ideal
- Titles can be long (50-200 chars) — use `custom_width` (200-400px) to control
- Bold key concepts; reserve fill color for warnings/highlights
- Use `Boundary` to group 2-4 siblings forming a sub-concept (1-2 per branch)

## Validation

Before writing the file, `generate()` / `generate_multi()` run deep validation:

| Check | Severity | Example |
|-------|----------|---------|
| Duplicate topic ID in a sheet | error | two nodes share id "topic_3" |
| Boundary range overflow | error | `Boundary(node, 0, 5)` but node has 3 children |
| Boundary on childless node | error | `Boundary(leaf, 0, 0)` |
| Summary range overflow | error | `Summary(node, 0, 9)` but node has 2 children |
| Dangling relationship endpoint | error | relationship points to a deleted node's id |
| Relationship to self | error | both ends are the same node |
| Sheet id not unique | error | two sheets both id "s1" |
| Unknown theme name | error | `theme="nonexistent"` |
| Image file does not exist | error | `image="/ghost/path.png"` |
| Theme id not in built-in set | error | manually-set theme id is invalid |
| Empty markerId | warning | `markers=[""]` |
| Non-string hyperlink | warning | `hyperlink=123` |

Errors raise `ValidationError` with a **locatable path** like
`sheet[0].root > child[1] > child[0]`. Fix the cited node and regenerate.
Warnings print but do not abort.

```python
from build_xmind import ValidationError
try:
    generate(root, output_path="out.xmind", relationships=rels, theme="dark")
except ValidationError as e:
    print(e)  # lists every error with paths
```

## Common Mistakes (v3 real-world)

These are the mistakes users actually hit with the library-mode API — not the
v2-era JSON pitfalls (which `T()` makes impossible).

1. **Calling `Boundary()` / `Summary()` before children are added.**
   The boundary is written immediately; if you add children *after*, the range
   no longer matches. Always: build children → then call Boundary/Summary.

2. **`Rich()` segments passed as a string instead of a list of tuples.**
   `Rich("作用: 入口")` silently produces one segment — but loses bolding.
   Use `Rich([("作用: ", True), ("入口", False)])`.

3. **Relationship endpoint is a *copy* of a node, not the same object.**
   `Relationship(T("A"), T("B"))` creates two brand-new nodes with new ids —
   the relationship points to nodes that aren't in the tree → dangling
   reference error. Keep the original node variable and pass *that*.

4. **`CLOCKWISE` on root but dense inner branches left as `CLOCKWISE`.**
   Radial layout on a branch with 10+ grandchildren crowds the outer ring.
   Set `structure_class=LOGIC_RIGHT` on dense inner branches explicitly.

5. **`custom_width` too small for the text.**
   A 200px width on a 60-char title renders as a tall thin column. Rule of
   thumb: ~7px per char → 60 chars needs ≥420px.

6. **Using `markers` as decoration.**
   Slapping random icons on nodes adds noise. Pick one scheme (priorities OR
   flags OR smileys) and apply consistently.

7. **Forgetting that relationships are sheet-level.**
   You can't put a `Relationship` inside a `T()` children list. Collect them
   and pass to `generate(..., relationships=[...])` or
   `build_sheet(..., relationships=[...])`.

8. **Image path is relative and CWD changed.** (P2)
   `image="logo.png"` resolves relative to the current working directory. If
   you generate from a different CWD than where the script runs, use an
   absolute path to avoid "file not found" validation errors.

## Complete Example

A knowledge map of a web framework, using relationships + markers + notes +
multi-sheet + theme + image:

```python
import sys
sys.path.insert(0, r"C:\Users\guozi\.workbuddy\skills\xmind_pro\scripts")
from build_xmind import (T, Rich, Boundary, Relationship, Markers,
                         build_sheet, generate_multi, CLOCKWISE, LOGIC_RIGHT)

# --- Sheet 1: 核心概念 (colorful theme) ---
routing = T("路由系统", markers=[Markers.PRIORITY_1], notes="框架的入口")
path_param = T("路径参数", markers=[Markers.FLAG_RED],
               notes="类型转换在此发生")
middleware = T("中间件")
root1 = T("Web 框架", [
    T("基础", [routing, T("请求/响应对象")], structure_class=CLOCKWISE),
    T("进阶", [middleware, T("依赖注入")], structure_class=CLOCKWISE),
    T("陷阱", [
        T("路由顺序敏感", fill="#FFCDD2", bold=True),
        T("异步中间件忘 await", fill="#FFCDD2", bold=True),
    ], structure_class=LOGIC_RIGHT),
], structure_class=CLOCKWISE)

Boundary(root1["children"]["attached"][2], 0, 1)  # 框住两个陷阱
rels1 = [Relationship(middleware, routing, "拦截")]
s1 = build_sheet("core", "核心概念", root1, relationships=rels1,
                 theme="colorful")

# --- Sheet 2: 实战清单 (dark theme + image) ---
root2 = T("上线清单", [
    T("必做", [
        T("健康检查", markers=[Markers.SYMBOL_CHECK]),
        T("日志接入", markers=[Markers.SYMBOL_CHECK]),
        T("限流配置", markers=[Markers.SYMBOL_QUESTION]),
    ]),
    T("建议", [T("链路追踪"), T("优雅关机")]),
], structure_class=LOGIC_RIGHT)

s2 = build_sheet("checklist", "上线清单", root2, theme="dark")

generate_multi([s1, s2], output_path="framework.xmind")
```

## Migration from xmind-generator v3

1. Change the import path to `xmind_pro/scripts`.
2. Existing code works as-is — `T / Rich / Boundary / generate` are unchanged.
3. Add new features incrementally:
   - P0: `relationships=`, `markers=`, `notes=`, `hyperlink=`, `label=`
   - P1: `generate_multi()`, `Summary()`
   - P2: `theme=`, `image=`

## Notes

- Requires Python 3.10+ (uses keyword-only args syntax).
- No external dependencies — only stdlib (`json`, `zipfile`, `os`, `sys`).
- Output is standard XMind Zen format; opens natively in XMind 2020+.
- Windows UTF-8 terminal output is handled automatically.
- Internal field `_image_file` is stripped before serialization — never appears
  in the final .xmind.
