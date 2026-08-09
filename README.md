# xmind_pro

> 用代码生成专业级 XMind 思维导图 —— 关系线、图标、备注、多画布、主题、图片、深度校验，以及跨课程统一的「知识库规范」。

**xmind_pro** is a Python library **and** a [WorkBuddy](https://www.workbuddy.cn) skill that generates valid **XMind Zen** `.xmind` files from structured topic outlines. It is a **backward-compatible superset** of `xmind-generator` v3: everything the base library can do, plus the things it can't — cross-branch relationship lines, node markers/notes/hyperlinks, multi-sheet files, theme presets, embedded images, deep structural validation, and a Unified Knowledge Spec that keeps your course notes consistent across Python / Docker / MySQL / Dify / Agent / RAG / MCP / FastAPI ….

---

## ✨ Features

| Tier     | Capability                | What it gives you                                            |
| -------- | ------------------------- | ------------------------------------------------------------ |
| **P0**   | Relationship lines        | Connect **any two nodes** across branches (not just parent→child) |
| **P0**   | Markers                   | 40+ built-in icon IDs (flags / priority / stars / smileys / arrows / symbols) |
| **P0**   | Hyperlink / Notes / Label | Attach links, rich notes, and tags to any node               |
| **P1**   | Multi-sheet               | One `.xmind` with several tabs                               |
| **P1**   | Summary nodes             | Floating summary over a sibling range (schema-verified)      |
| **P1**   | Deep validation           | Duplicate IDs, boundary/summary overflow, dangling/self-loop relationships, sheet-id collisions — all with **locatable paths** |
| **P2**   | Theme system              | 4 presets: `classic` / `dark` / `colorful` / `minimal`       |
| **P2**   | Image nodes               | Embed local PNG/JPG/GIF/SVG/BMP/WEBP into the `.xmind`       |
| **v1.4** | Unified Knowledge Spec    | Consistent structure / labels / colors across all courses via `module` / `knowledge` / `K` / `confuse_rel` |
| **v1.4** | Study-label system        | 9 labels (必学 / 面试重点 / 企业高频 / 动手编码 / 易踩坑 / 易混淆 …) with auto emoji + marker |
| **v1.4** | Unified palette           | Blue (module) / Green (knowledge) / Black (content) / Red (trap) / Orange (highlight) |

Zero external dependencies — **pure Python standard library** (`json`, `zipfile`, `os`, `sys`). Output opens natively in **XMind 2020+**.

---

## 📦 Installation

### As a WorkBuddy skill

The skill package lives in the nested `xmind_pro/` folder of this repo:

```
xmind_pro/                      ← repo root (this folder)
└── xmind_pro/                  ← the actual skill package
    ├── SKILL.md
    ├── README.md               ← skill install guide
    ├── references/
    │   └── unified_knowledge_spec.md
    └── scripts/
        └── build_xmind.py
```

Copy the inner `xmind_pro/` directory into your skills folder:

- **Windows**: `C:\Users\<用户名>\.workbuddy\skills\xmind_pro\`
- **macOS / Linux**: `~/.workbuddy/skills/xmind_pro/`

Expected layout after install:

```
~/.workbuddy/skills/xmind_pro/
├── SKILL.md
└── scripts/
    └── build_xmind.py
```

Restart WorkBuddy — the skill is now available. See the in-package `README.md` for details.

### As a standalone library

No `pip install` required. Just put `scripts/` on your Python path:

```python
import sys
sys.path.insert(0, r"/path/to/xmind_pro/scripts")
from build_xmind import T, generate
```

Requires **Python 3.10+**.

### Quick self-test

```bash
python xmind_pro/scripts/build_xmind.py test.xmind
```

If it produces `test.xmind` and prints node/relationship statistics, you're good to go.

---

## 🚀 Quick Start

```python
import sys
sys.path.insert(0, r"/path/to/xmind_pro/scripts")
from build_xmind import T, generate, Markers, Relationship, CLOCKWISE

# Build a styled, cross-linked topic tree
python = T("Python", [
    T("基础语法"),
    T("并发编程", markers=[Markers.PRIORITY_1], notes="threading / asyncio 重点"),
])
docker = T("Docker", [
    T("镜像", notes="docker build / pull"),
    T("容器", hyperlink="https://docs.docker.com"),
])

root = T("我的知识库", [python, docker], structure_class=CLOCKWISE)

# Cross-branch link between two different branches
rel = Relationship(python["children"]["attached"][1],
                   docker["children"]["attached"][0], "都讲隔离")

generate(root, output_path="kb.xmind",
         sheet_title="知识库",
         relationships=[rel],
         theme="classic")
```

Run it and double-click `kb.xmind` in XMind.

---

## 📖 Core API

| Helper                                                       | Purpose                                                      |
| ------------------------------------------------------------ | ------------------------------------------------------------ |
| `T(title, children, *, bold, fill, custom_width, position, structure_class, markers, hyperlink, notes, label, image)` | Styled topic + metadata + image                              |
| `Rich(segments, children, *, …)`                             | Topic with partial-text bold + metadata + image              |
| `Boundary(parent, start_idx, end_idx)`                       | Visual boundary grouping siblings                            |
| `Summary(parent, start_idx, end_idx, title)`                 | Floating summary over a sibling range (P1)                   |
| `Relationship(a, b, title, *, style)`                        | Cross-branch connection line (P0)                            |
| `Markers`                                                    | 40+ common XMind marker ID constants                         |
| `THEMES` / `THEME_NAMES`                                     | 4 built-in theme presets + name list (P2)                    |
| `build_sheet(id, title, root, *, relationships, theme)`      | Build a complete sheet                                       |
| `generate(root, output_path, sheet_title, *, relationships, theme, verbose)` | Single-sheet entry point                                     |
| `generate_multi(sheets, output_path, *, verbose)`            | Multi-sheet entry point (P1)                                 |
| `ValidationError`                                            | Raised when deep validation fails                            |
| `CLOCKWISE` / `LOGIC_RIGHT` / `LOGIC_LEFT`                   | Layout-class constants                                       |
| `module(title, children, **kw)`                              | 📘 1st-level module node (blue) — v1.4                        |
| `knowledge(title, children, *, template, **kw)`              | 📗 2nd-level knowledge node (green); `template=True` auto-attaches the standard sub-structure — v1.4 |
| `K(title, label, **kw)`                                      | Node with a study label (auto emoji + marker) — v1.4         |
| `confuse_rel(a, b, note)`                                    | "🔍 易混淆" relationship line — v1.4                          |
| `STUDY_LABELS` / `STUDY_LABEL_NAMES`                         | 9 study-label constants — v1.4                               |
| `COLOR_SCHEME`                                               | Unified palette (blue/green/black/red/orange) — v1.4         |
| `KNOWLEDGE_TEMPLATE` / `STUDY_TEMPLATE`                      | Standard structure templates — v1.4                          |

### Layout tip

- Default layout is `LOGIC_RIGHT` (logic tree) — stays readable even with unbalanced branches.
- Use `CLOCKWISE` (radial) for 4–6 balanced top-level branches on a knowledge overview.
- Common pattern: `CLOCKWISE` on the root, `LOGIC_RIGHT` on dense inner branches.

---

## 🎨 Unified Knowledge Spec (v1.4)

For course / study notes, xmind_pro ships a **cross-course convention** so every mind map looks the same:

```
📘 一级（模块 / 课程章节）          ← blue,   module()
    │
    ├── 📗 二级（知识点）           ← green,  knowledge()
    │      ├── 📙 作用（是什么）
    │      ├── 📙 原理（为什么）
    │      ├── 📙 流程（怎么做）
    │      ├── 📙 优缺点
    │      ├── 📙 使用场景
    │      └── 📙 面试重点 ⭐⭐⭐
    └── 📗 相关知识
```

9 study labels auto-render emoji + markers: `必学` ⭐⭐⭐⭐⭐ · `面试重点` ⭐⭐⭐⭐ · `掌握` ⭐⭐⭐ · `了解` ⭐⭐ · `企业高频` 🔥 · `动手编码` 💻 · `易踩坑` ⚠️ · `易混淆` 🔍 · `面试常问` 📌.

Confusing-concept pairs are shown side-by-side: adjacent siblings via `Boundary()`, cross-branch via `confuse_rel()`.

Full spec → [`xmind_pro/references/unified_knowledge_spec.md`](xmind_pro/references/unified_knowledge_spec.md).

```python
from build_xmind import module, knowledge, K, confuse_rel, generate, CLOCKWISE

m1 = module("① 低代码平台", [
    K("Workflow", label="必学"),
    K("Code Node", label="动手编码"),
])
m2 = module("② RAG", [
    knowledge("Embedding", template=True),   # auto: 作用/原理/流程/优缺点/使用场景/面试重点
])
root = T("AI 应用开发", [m1, m2], structure_class=CLOCKWISE)
generate(root, output_path="ai_app_dev.xmind", theme="classic")
```

---

## ✅ Validation

`generate()` / `generate_multi()` run deep validation **before** writing the file:

| Check                                 | Severity               |
| ------------------------------------- | ---------------------- |
| Duplicate topic ID in a sheet         | error                  |
| Boundary / Summary range overflow     | error                  |
| Boundary on a childless node          | error                  |
| Dangling relationship endpoint        | error                  |
| Relationship to self                  | error                  |
| Sheet id not unique                   | error                  |
| Unknown theme name                    | error                  |
| Image file does not exist             | error                  |
| Empty markerId / non-string hyperlink | warning (non-aborting) |

Errors raise `ValidationError` with a **locatable path** like `sheet[0].root > child[1] > child[0]`:

```python
from build_xmind import ValidationError
try:
    generate(root, output_path="out.xmind", relationships=rels, theme="dark")
except ValidationError as e:
    print(e)   # every error with its path
```

---

## 🔄 Backward compatibility

xmind_pro is a **superset** of `xmind-generator` v3. Existing v3 code works unchanged — just repoint the import to `xmind_pro/scripts`. New features are opt-in via optional parameters or new functions; nothing old breaks.

```python
# v3 code — still works
from build_xmind import T, Rich, Boundary, generate
```

---

## 🛡️ Security

- Standard library only (`json` / `zipfile` / `os` / `sys`) — **no third-party packages**.
- No network requests, no `subprocess`, no `eval` / `exec`.
- The only file read is the user-specified image (read-only); the only write is the user-specified `.xmind` output path.

---

## 📁 Repository layout

```
xmind_pro/                         ← repo root
├── README.md                      ← this file
└── xmind_pro/                     ← skill package
    ├── SKILL.md                   ← full API reference, design guide, examples
    ├── README.md                  ← skill install guide
    ├── references/
    │   └── unified_knowledge_spec.md
    └── scripts/
        └── build_xmind.py         ← core library (stdlib only)
```

For the complete API reference, design guidelines, knowledge-map templates, and the full worked example, see [`xmind_pro/SKILL.md`](xmind_pro/SKILL.md).

---

## 📄 License

No license file is included yet. If you intend to publish this on GitHub, **add a `LICENSE` file** (MIT is a common choice for skill/library packages) so others can use and contribute to it.
