# xmind_pro 技能包 v1.4

## 安装方法

### 方式一：手动安装（推荐）

1. 解压本 zip 包，得到 `xmind_pro/` 目录（含 `SKILL.md` 和 `scripts/build_xmind.py`）
2. 将整个 `xmind_pro/` 目录复制到目标电脑的技能目录：
   - **Windows**: `C:\Users\<用户名>\.workbuddy\skills\xmind_pro\`
   - **macOS / Linux**: `~/.workbuddy/skills/xmind_pro/`
3. 确保目录结构如下：
   ```
   ~/.workbuddy/skills/xmind_pro/
   ├── SKILL.md
   └── scripts/
       └── build_xmind.py
   ```
4. 重启 WorkBuddy，技能即可使用

### 方式二：通过 WorkBuddy 导入

如果 WorkBuddy 支持技能导入功能，直接用导入功能选择本 zip 包。

## 环境要求

- Python 3.10+（仅依赖标准库，无需 pip install 任何包）
- XMind 2020+（用于打开生成的 .xmind 文件）

## 技能能力总览

| 等级 | 能力 | 说明 |
|------|------|------|
| P0 | Relationship 关系线 | 跨分支连接任意两个节点 |
| P0 | Markers 图标标记 | 40+ 内置图标（旗帜/优先级/星星/表情等） |
| P0 | Hyperlink / Notes / Label | 节点超链接、备注、标签 |
| P1 | Multi-sheet 多画布 | 一个 .xmind 含多个标签页 |
| P1 | Summary 概要节点 | 浮动概要概括一组子节点（格式已验证） |
| P1 | Deep Validation 深度校验 | 重复 ID / 越界 / 悬空关系线等，带可定位路径 |
| P2 | Theme 主题系统 | 4 套预设主题（classic/dark/colorful/minimal） |
| P2 | Image 图片节点 | 本地图片嵌入 .xmind |
| v1.4 | 统一知识库规范 | 跨课程统一结构/标签/配色，`module`/`knowledge`/`K`/`confuse_rel` |
| v1.4 | 学习标签体系 | 9 个标签（必学/面试重点/企业高频/动手编码/易踩坑/易混淆…）自动 emoji+marker |
| v1.4 | 统一配色 | 蓝(模块)/绿(知识点)/黑(内容)/红(陷阱)/橙(高亮) |

## 快速验证

安装后，运行以下命令验证技能是否正常工作：

```bash
python ~/.workbuddy/skills/xmind_pro/scripts/build_xmind.py test.xmind
```

如果生成 `test.xmind` 并打印节点统计信息，说明安装成功。

## 向后兼容

本技能是 `xmind-generator` v3 的超集。原有 v3 代码无需任何修改，只需将
import 路径指向 `xmind_pro/scripts` 即可。

## 文件清单

```
xmind_pro/
├── SKILL.md                      # 技能文档（API 参考、设计指南、统一规范、示例）
├── README.md                     # 本安装说明
├── references/
│   └── unified_knowledge_spec.md # 统一知识库规范（跨课程通用）
└── scripts/
    └── build_xmind.py            # 核心库（纯 stdlib，无外部依赖）
```

## 安全说明

- 仅使用 Python 标准库（json / zipfile / os / sys）
- 无网络请求、无 subprocess 调用、无 eval/exec
- 唯一的文件读取操作是读取用户指定的图片文件（只读模式）
- 文件写入仅限用户指定的 .xmind 输出路径
- 安全等级：P2（安全）
