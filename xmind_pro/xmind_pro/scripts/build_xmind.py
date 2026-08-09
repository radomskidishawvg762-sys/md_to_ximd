"""
XMind Zen format generator — xmind_pro v1.4 (P0 + P1 + P2 + Unified Knowledge Spec)

Backward-compatible superset of xmind-generator v3. All v3 code keeps working
unchanged; new capabilities are added via optional params or new functions.

v1.4 (Unified Knowledge Spec):
  - 统一知识库规范，适用于所有课程（Python/Docker/Linux/MySQL/Dify/Agent/
    RAG/MCP/FastAPI …）保持一致结构、标签、配色
  - STUDY_LABELS: 9 个学习标签（必学/面试重点/掌握/了解/企业高频/动手编码/
    易踩坑/易混淆/面试常问），自动 emoji + marker
  - COLOR_SCHEME: 蓝(模块)/绿(知识点)/黑(内容)/红(陷阱)/橙(高亮) 配色
  - module() / knowledge() / K() / confuse_rel() 便捷函数
  - KNOWLEDGE_TEMPLATE / STUDY_TEMPLATE 统一结构模板

P0 (core gaps):
  - Relationship(node_a, node_b, title)  — cross-branch connection lines
  - T()/Rich() gain: markers, hyperlink, notes, label
  - Markers constants object for IDE autocompletion
  - Default-layout contradiction fixed (LOGIC_RIGHT = safe default)

P1 (reliability & multi-sheet):
  - generate_multi(sheets, ...)  — multi-sheet .xmind files
  - Summary(parent, s, e, title) — floating summary nodes
  - Deep validation: duplicate IDs, Boundary/Summary overflow, dangling
    relationships, self-loop, sheet id collision — all with locatable paths
  - ValidationError exception replaces silent assertion

P2 (polish):
  - Theme system: 4 built-in themes (classic / dark / colorful / minimal),
    apply via generate(..., theme="dark") or build_sheet(..., theme="dark")
  - Image nodes: T(image="path/to/img.png") embeds the image into the .xmind
    (written to resources/ inside the zip, referenced via xap:resources/)
  - Validation extended: theme name validity, image file existence

Usage (single sheet, full P2):
    import sys
    sys.path.insert(0, r"<path>/xmind_pro/scripts")
    from build_xmind import T, generate, Markers

    root = T("主题", [
        T("带图节点", image="logo.png", markers=[Markers.FLAG_RED]),
        T("普通节点"),
    ])
    generate(root, output_path="out.xmind", theme="dark")
"""

import json
import zipfile
import os
import sys

# Fix Windows terminal garbled Chinese output
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except (AttributeError, Exception):
        pass

# Global counter for unique IDs
_counter = [0]


def topic_id():
    _counter[0] += 1
    return f"topic_{_counter[0]}"


# ============================================================
# Layout constants
# ============================================================
LOGIC_RIGHT = "org.xmind.ui.logic.right"      # 向右逻辑树（安全默认）
CLOCKWISE = "org.xmind.ui.map.clockwise"      # 顺时针放射状（平衡 4-6 分支时显式启用）
LOGIC_LEFT = "org.xmind.ui.logic.left"        # 向左逻辑树


# ============================================================
# Markers — common XMind marker IDs (for IDE autocompletion)
# ============================================================
class Markers:
    # Flags
    FLAG_RED = "flag-red"
    FLAG_BLUE = "flag-blue"
    FLAG_GREEN = "flag-green"
    FLAG_ORANGE = "flag-orange"
    FLAG_PURPLE = "flag-purple"
    FLAG_GRAY = "flag-gray"
    FLAG_BLACK = "flag-black"
    # Priority (1 = highest)
    PRIORITY_1 = "priority-1"
    PRIORITY_2 = "priority-2"
    PRIORITY_3 = "priority-3"
    PRIORITY_4 = "priority-4"
    PRIORITY_5 = "priority-5"
    PRIORITY_6 = "priority-6"
    PRIORITY_7 = "priority-7"
    PRIORITY_8 = "priority-8"
    PRIORITY_9 = "priority-9"
    # Stars
    STAR_BLUE = "star-blue"
    STAR_GREEN = "star-green"
    STAR_ORANGE = "star-orange"
    STAR_PURPLE = "star-purple"
    STAR_RED = "star-red"
    STAR_YELLOW = "star-yellow"
    # Smileys
    SMILEY_LAUGH = "smiley-laugh"
    SMILEY_SMILE = "smiley-smile"
    SMILEY_NEUTRAL = "smiley-neutral"
    SMILEY_FROWN = "smiley-frown"
    # People
    PEOPLE_RED = "people-red"
    PEOPLE_BLUE = "people-blue"
    PEOPLE_GREEN = "people-green"
    PEOPLE_ORANGE = "people-orange"
    PEOPLE_PURPLE = "people-purple"
    # Arrows
    ARROW_UP = "arrow-up"
    ARROW_RIGHT = "arrow-right"
    ARROW_DOWN = "arrow-down"
    ARROW_LEFT = "arrow-left"
    # Misc
    SYMBOL_QUESTION = "symbol-question"
    SYMBOL_EXCLAMATION = "symbol-exclamation"
    SYMBOL_CHECK = "symbol-check"
    SYMBOL_NO = "symbol-no"

    @classmethod
    def all(cls):
        out = []
        for name in dir(cls):
            if name.isupper() and not name.startswith("_"):
                out.append(getattr(cls, name))
        return out


# ============================================================
# 统一知识库规范 (Unified Knowledge Spec) — v1.4 新增
# 适用于所有课程：Python / Docker / Linux / Redis / MySQL / LangChain /
# Dify / Agent / RAG / MCP / FastAPI … 整套知识体系保持统一结构、统一标签、
# 统一配色，复习时一目了然。
#
#   📘 一级（模块 / 课程章节）  → 蓝色，用 module()
#   📗 二级（知识点）          → 绿色，用 knowledge()，可自动挂标准子结构
#   ⚫ 三级及以下（具体内容）   → 默认黑/灰，用 T() / K()
#   学习标签 ⭐🔥💻⚠️🔍📌      → 用 K(title, label="...") 一键附加
#   易混淆对比                 → confuse_rel() 生成关系线，或 Boundary 框兄弟节点
# ============================================================

# --- 学习标签体系：key → {emoji, marker, desc} ---
STUDY_LABELS = {
    "必学":     {"emoji": "⭐⭐⭐⭐⭐", "marker": "priority-1",      "desc": "核心必学，必须掌握"},
    "面试重点": {"emoji": "⭐⭐⭐⭐",   "marker": "priority-2",      "desc": "面试高频考点"},
    "掌握":     {"emoji": "⭐⭐⭐",     "marker": "priority-3",      "desc": "重要，需熟练"},
    "了解":     {"emoji": "⭐⭐",       "marker": "priority-4",      "desc": "了解即可"},
    "企业高频": {"emoji": "🔥",         "marker": "flag-red",        "desc": "企业非常常见"},
    "动手编码": {"emoji": "💻",         "marker": "symbol-check",    "desc": "一定会写代码"},
    "易踩坑":   {"emoji": "⚠️",         "marker": "flag-orange",     "desc": "容易出错"},
    "易混淆":   {"emoji": "🔍",         "marker": "symbol-question", "desc": "易混淆知识点"},
    "面试常问": {"emoji": "📌",         "marker": "priority-2",      "desc": "面试常问"},
}
STUDY_LABEL_NAMES = list(STUDY_LABELS.keys())

# --- 统一配色体系 ---
COLOR_SCHEME = {
    "module":         "#415DDD",  # 📘 一级模块 蓝
    "module_light":   "#E8EAF6",  # 一级模块浅底
    "knowledge":      "#43A047",  # 📗 二级知识点 绿
    "knowledge_light":"#E8F5E9",  # 二级知识点浅底
    "content":        "#333333",  # ⚫ 具体内容 深灰黑
    "content_light":  "#F5F5F5",  # 具体内容浅底
    "warning":        "#FFCDD2",  # ⚠️ 易踩坑/陷阱 红
    "highlight":      "#FFE0B2",  # 高亮 橙
}

# --- 统一结构模板 ---
# 二级知识点的标准子结构：📗知识点 → 📙作用/原理/流程/优缺点/使用场景/面试重点
KNOWLEDGE_TEMPLATE = ["作用", "原理", "流程", "优缺点", "使用场景", "面试重点"]

# 通用技术主题展开模板：概念→原理→流程→API→示例→易混淆→面试重点→企业实践→总结
STUDY_TEMPLATE = ["概念", "原理", "流程", "常用命令/API", "示例",
                  "易混淆", "面试重点", "企业实践", "总结"]


# ============================================================
# 统一规范便捷函数
# ============================================================
def module(title, children=None, **kwargs):
    """
    一级模块节点（📘 蓝色，课程章节 / 大模块）。
    默认蓝色填充 + 加粗。其余参数同 T()。

        module("低代码平台", [T("Coze"), T("Dify")])
    """
    kwargs.setdefault("fill", COLOR_SCHEME["module"])
    kwargs.setdefault("bold", True)
    return T(title, children, **kwargs)


def knowledge(title, children=None, *, template=False, **kwargs):
    """
    二级知识点节点（📗 绿色）。

    template=True 时自动挂载标准子结构（作用/原理/流程/优缺点/使用场景/
    面试重点），适合需要系统展开的知识点。

        knowledge("Workflow", template=True)            # 自动标准子结构
        knowledge("Agent", [T("组成"), T("应用")])       # 自定义子结构
    """
    if template:
        existing = list(children) if children else []
        existing += [T(name) for name in KNOWLEDGE_TEMPLATE]
        children = existing
    kwargs.setdefault("fill", COLOR_SCHEME["knowledge_light"])
    return T(title, children, **kwargs)


def K(title, label=None, **kwargs):
    """
    带学习标签的知识点节点：自动在标题前追加 emoji，并附对应 marker。

    label: 取自 STUDY_LABELS 的 key —— "必学" / "面试重点" / "掌握" /
           "了解" / "企业高频" / "动手编码" / "易踩坑" / "易混淆" / "面试常问"。
           为 None 时等价于 T()。

        K("Workflow", label="必学")            # → "⭐⭐⭐⭐⭐ Workflow"
        K("ReRank", label="企业高频")          # → "🔥 ReRank"
        K("Chunk", label="易踩坑", notes="...") # → "⚠️ Chunk"
    """
    if not label:
        return T(title, **kwargs)
    info = STUDY_LABELS.get(label)
    if not info:
        raise ValidationError(
            f"未知学习标签 '{label}'，可选: {STUDY_LABEL_NAMES}"
        )
    full_title = f"{info['emoji']} {title}"
    markers = kwargs.pop("markers", None) or []
    markers = list(markers) + [info["marker"]]
    return T(full_title, markers=markers, **kwargs)


def confuse_rel(node_a, node_b, note=""):
    """
    生成一对易混淆概念的关系线（跨分支用）。
    兄弟节点建议改用 Boundary 框住两者。

    返回 Relationship 对象，title 标注 "🔍 易混淆"。
        generate(root, relationships=[confuse_rel(a, b)])
    """
    title = f"🔍 易混淆{('：' + note) if note else ''}"
    return Relationship(node_a, node_b, title)


# ============================================================
# Themes — 4 built-in presets (P2)
# Each theme defines styles for map / centralTopic / mainTopic / subTopic /
# floatingTopic / boundary / relationship / summary.
# ============================================================
def _theme_obj(theme_id, name, map_fill, central, main, sub, floating,
               boundary, relationship, summary):
    """Build a theme dict in XMind Zen theme.json format."""
    return {
        "id": theme_id,
        "name": name,
        "type": "theme",
        "map": {"properties": {"svg:fill": map_fill}},
        "centralTopic": {"properties": central},
        "mainTopic": {"properties": main},
        "subTopic": {"properties": sub},
        "floatingTopic": {"properties": floating},
        "boundary": {"properties": boundary},
        "relationship": {"properties": relationship},
        "summary": {"properties": summary},
    }


THEMES = {
    "classic": _theme_obj(
        "theme__classic", "Classic",
        map_fill="#FFFFFF",
        central={"fo:font-family": "sans-serif", "fo:font-size": "20",
                 "fo:font-weight": "bold", "svg:fill": "#415DDD",
                 "fo:color": "#FFFFFF"},
        main={"fo:font-family": "sans-serif", "fo:font-size": "16",
              "fo:font-weight": "bold", "svg:fill": "#E8E8E8",
              "fo:color": "#333333"},
        sub={"fo:font-family": "sans-serif", "fo:font-size": "14",
             "svg:fill": "#F5F5F5", "fo:color": "#333333"},
        floating={"fo:font-size": "14", "svg:fill": "#FFFFFF",
                  "fo:color": "#333333"},
        boundary={"svg:fill": "#E8F0FE", "fo:color": "#333333",
                  "line-width": "1.0", "svg:stroke": "#415DDD"},
        relationship={"line-width": "1.0", "svg:stroke": "#666666",
                      "fo:color": "#333333", "fo:font-size": "12"},
        summary={"svg:fill": "#F5F5F5", "fo:color": "#333333",
                 "line-width": "1.0", "svg:stroke": "#666666"},
    ),
    "dark": _theme_obj(
        "theme__dark", "Dark",
        map_fill="#1E1E1E",
        central={"fo:font-family": "sans-serif", "fo:font-size": "20",
                 "fo:font-weight": "bold", "svg:fill": "#534AB7",
                 "fo:color": "#EEEDFE"},
        main={"fo:font-family": "sans-serif", "fo:font-size": "16",
              "fo:font-weight": "bold", "svg:fill": "#3C3489",
              "fo:color": "#CECBF6"},
        sub={"fo:font-family": "sans-serif", "fo:font-size": "14",
             "svg:fill": "#2C2C2A", "fo:color": "#AFA9EC"},
        floating={"fo:font-size": "14", "svg:fill": "#26215C",
                  "fo:color": "#CECBF6"},
        boundary={"svg:fill": "#26215C", "fo:color": "#CECBF6",
                  "line-width": "1.0", "svg:stroke": "#7F77DD"},
        relationship={"line-width": "1.0", "svg:stroke": "#7F77DD",
                      "fo:color": "#CECBF6", "fo:font-size": "12"},
        summary={"svg:fill": "#2C2C2A", "fo:color": "#AFA9EC",
                 "line-width": "1.0", "svg:stroke": "#7F77DD"},
    ),
    "colorful": _theme_obj(
        "theme__colorful", "Colorful",
        map_fill="#FFFFFF",
        central={"fo:font-family": "sans-serif", "fo:font-size": "20",
                 "fo:font-weight": "bold", "svg:fill": "#D85A30",
                 "fo:color": "#FFFFFF"},
        main={"fo:font-family": "sans-serif", "fo:font-size": "16",
              "fo:font-weight": "bold", "svg:fill": "#EF9F27",
              "fo:color": "#FFFFFF"},
        sub={"fo:font-family": "sans-serif", "fo:font-size": "14",
             "svg:fill": "#5DCAA5", "fo:color": "#04342C"},
        floating={"fo:font-size": "14", "svg:fill": "#F4C0D1",
                  "fo:color": "#4B1528"},
        boundary={"svg:fill": "#FAECE7", "fo:color": "#712B13",
                  "line-width": "1.5", "svg:stroke": "#D85A30"},
        relationship={"line-width": "1.5", "svg:stroke": "#D4537E",
                      "fo:color": "#4B1528", "fo:font-size": "12"},
        summary={"svg:fill": "#FAEEDA", "fo:color": "#412402",
                 "line-width": "1.0", "svg:stroke": "#EF9F27"},
    ),
    "minimal": _theme_obj(
        "theme__minimal", "Minimal",
        map_fill="#FFFFFF",
        central={"fo:font-family": "sans-serif", "fo:font-size": "18",
                 "fo:font-weight": "bold", "svg:fill": "#FFFFFF",
                 "fo:color": "#2C2C2A", "svg:stroke": "#5F5E5A",
                 "line-width": "1.0"},
        main={"fo:font-family": "sans-serif", "fo:font-size": "15",
              "fo:font-weight": "500", "svg:fill": "#FFFFFF",
              "fo:color": "#444441"},
        sub={"fo:font-family": "sans-serif", "fo:font-size": "13",
             "svg:fill": "#FFFFFF", "fo:color": "#5F5E5A"},
        floating={"fo:font-size": "13", "svg:fill": "#FFFFFF",
                  "fo:color": "#888780"},
        boundary={"svg:fill": "none", "fo:color": "#5F5E5A",
                  "line-width": "0.5", "svg:stroke": "#B4B2A9"},
        relationship={"line-width": "0.5", "svg:stroke": "#888780",
                      "fo:color": "#5F5E5A", "fo:font-size": "12"},
        summary={"svg:fill": "none", "fo:color": "#5F5E5A",
                 "line-width": "0.5", "svg:stroke": "#B4B2A9"},
    ),
}

THEME_NAMES = list(THEMES.keys())


# ============================================================
# Validation
# ============================================================
class ValidationError(Exception):
    """Raised when generated content fails deep validation."""
    pass


# ============================================================
# Core topic builder — supports full styling + metadata + image (P2)
# ============================================================
def T(title, children=None, *, bold=False, fill=None, custom_width=None,
      position=None, structure_class=LOGIC_RIGHT,
      markers=None, hyperlink=None, notes=None, label=None,
      image=None):
    """
    Create a topic dict in XMind Zen format with optional styling & metadata.

    v3 params (unchanged):
        title            : str — node display text
        children         : list of topic dicts, or None
        bold             : bool — bold the entire title (font-weight: 700)
        fill             : str — fill color hex, e.g. "#FFE0B2"
        custom_width     : int — fixed node width in pixels
        position         : (x, y) tuple — free-position the node
        structure_class  : str — layout class for this node's children.
                          Default LOGIC_RIGHT (safe for unbalanced trees);
                          pass CLOCKWISE for balanced 4-6 branch knowledge maps.

    P0 params (optional):
        markers    : list of marker IDs, e.g. ["flag-red", "priority-1"]
        hyperlink  : str — URL attached to the node.
        notes      : str — plain-text note shown in XMind notes panel.
        label      : str or list[str] — extra label(s) on the node.

    P2 param (optional):
        image      : str — local path to an image file (png/jpg/gif/svg).
                     The image is embedded into the .xmind at generation
                     time. The topic shows the image alongside its title.

    Returns: dict — properly formatted XMind topic node
    """
    t = {
        "id": topic_id(),
        "structureClass": structure_class,
        "title": title
    }

    # Style properties
    style_props = {}
    if bold:
        style_props["fo:font-weight"] = "700"
    if fill:
        style_props["fill-pattern"] = "solid"
    if style_props:
        t["style"] = {
            "id": f"style_{topic_id()}",
            "properties": style_props
        }
        if fill:
            t["style"]["properties"]["svg:fill"] = fill

    if custom_width:
        t["customWidth"] = custom_width

    if position:
        t["position"] = {"x": position[0], "y": position[1]}

    if children:
        t["children"] = {"attached": children}

    # --- P0 metadata ---
    if markers:
        mlist = markers if isinstance(markers, list) else [markers]
        t["markers"] = [{"markerId": m} for m in mlist]

    if hyperlink:
        t["hyperlink"] = hyperlink

    if notes:
        t["notes"] = {"plain": {"content": notes}}

    if label:
        labels = label if isinstance(label, list) else [label]
        t["labels"] = labels

    # --- P2 image ---
    if image:
        ext = os.path.splitext(image)[1].lstrip(".")
        resource_name = f"img_{t['id']}.{ext}" if ext else f"img_{t['id']}"
        t["image"] = {"src": f"xap:resources/{resource_name}"}
        t["_image_file"] = image  # internal field, removed before serialization

    return t


# ============================================================
# Rich text helper — partial bold within a single node
# ============================================================
def Rich(segments, children=None, *, custom_width=None, fill=None,
         structure_class=LOGIC_RIGHT,
         markers=None, hyperlink=None, notes=None, label=None,
         image=None):
    """
    Create a topic with attributedTitle (rich text) for partial-text formatting.

    segments : list of (text, bold) tuples or (text, attrs_dict) tuples
               - (text, True)  -> bold this segment
               - (text, False) -> normal text
               - (text, {"fo:font-weight": "400"}) -> custom attributes
    children, custom_width, fill, structure_class : same as T()

    P0 params: markers, hyperlink, notes, label — same semantics as T().
    P2 param:  image — same semantics as T().
    """
    title_parts = []
    attributed = []
    for seg in segments:
        if isinstance(seg, tuple):
            text = seg[0]
            attr_flag = seg[1]
            title_parts.append(text)
            if isinstance(attr_flag, dict):
                attributed.append({"text": text, **attr_flag})
            elif attr_flag is True:
                attributed.append({"text": text, "fo:font-weight": "700"})
            else:
                attributed.append({"text": text})
        else:
            title_parts.append(seg)
            attributed.append({"text": seg})

    title = "".join(title_parts)
    t = {
        "id": topic_id(),
        "structureClass": structure_class,
        "title": title,
        "attributedTitle": attributed
    }

    style_props = {}
    if fill:
        style_props["fill-pattern"] = "solid"
        style_props["svg:fill"] = fill
    if style_props:
        t["style"] = {
            "id": f"style_{topic_id()}",
            "properties": style_props
        }

    if custom_width:
        t["customWidth"] = custom_width

    if children:
        t["children"] = {"attached": children}

    # --- P0 metadata ---
    if markers:
        mlist = markers if isinstance(markers, list) else [markers]
        t["markers"] = [{"markerId": m} for m in mlist]

    if hyperlink:
        t["hyperlink"] = hyperlink

    if notes:
        t["notes"] = {"plain": {"content": notes}}

    if label:
        labels = label if isinstance(label, list) else [label]
        t["labels"] = labels

    # --- P2 image ---
    if image:
        ext = os.path.splitext(image)[1].lstrip(".")
        resource_name = f"img_{t['id']}.{ext}" if ext else f"img_{t['id']}"
        t["image"] = {"src": f"xap:resources/{resource_name}"}
        t["_image_file"] = image  # internal field, removed before serialization

    return t


# ============================================================
# Boundary helper — visual grouping of sibling nodes
# ============================================================
def Boundary(parent_node, start_idx, end_idx):
    """
    Add a boundary grouping parent_node's children from start_idx to end_idx
    (inclusive, 0-based). Call AFTER children are added. Modifies in place.
    """
    if "boundaries" not in parent_node:
        parent_node["boundaries"] = []
    parent_node["boundaries"].append({
        "id": f"boundary_{topic_id()}",
        "range": f"({start_idx},{end_idx})"
    })
    return parent_node


# ============================================================
# Summary helper — group siblings with a summary node (P1)
# ============================================================
def Summary(parent_node, start_idx, end_idx, title):
    """
    Add a summary node covering parent_node's children from start_idx to
    end_idx (inclusive, 0-based). The summary appears as a floating node
    connected to the grouped range. Call AFTER children are added.

    Format verified against XMind official schema:
    https://github.com/xmindltd/xmind-model/blob/master/schemas/topic.json
    — summary topics MUST go into children.summary (not detached).
    """
    summary_topic = T(title)
    if "summaries" not in parent_node:
        parent_node["summaries"] = []
    parent_node["summaries"].append({
        "id": f"summary_{topic_id()}",
        "range": f"({start_idx},{end_idx})",
        "topicId": summary_topic["id"]
    })
    if "children" not in parent_node:
        parent_node["children"] = {}
    parent_node["children"].setdefault("summary", []).append(summary_topic)
    return parent_node


# ============================================================
# Relationship helper — cross-branch connection line (P0)
# ============================================================
class Relationship:
    """
    Define a relationship (connection line) between two nodes.

        a = T("概念A")
        b = T("概念B")
        root = T("根", [a, b])
        generate(root, relationships=[Relationship(a, b, "互为反例")])
    """
    STYLE_DASH = "org.xmind.ui.relationship.dashed"
    STYLE_DOT = "org.xmind.ui.relationship.dotted"

    def __init__(self, node_a, node_b, title="", *, style=None):
        self.end1Id = node_a["id"] if isinstance(node_a, dict) else node_a
        self.end2Id = node_b["id"] if isinstance(node_b, dict) else node_b
        self.title = title
        self.style = style

    def to_dict(self, rid):
        d = {
            "id": rid,
            "end1Id": self.end1Id,
            "end2Id": self.end2Id
        }
        if self.title:
            d["title"] = self.title
        if self.style:
            d["style"] = {"id": f"relstyle_{rid}", "properties": {"line-style": self.style}}
        return d


# ============================================================
# Sheet builder — now supports theme (P2)
# ============================================================
def build_sheet(sheet_id, sheet_title, root_topic, *, extensions=None,
                relationships=None, theme=None):
    """
    Build a complete sheet dict.

    relationships : list of Relationship objects (P0).
    theme         : str — theme name from THEMES (P2). One of:
                    "classic" / "dark" / "colorful" / "minimal".
                    None means no theme (XMind uses its default).
    """
    sheet = {
        "id": sheet_id,
        "class": "sheet",
        "title": sheet_title,
        "extensions": extensions or [],
        "topicPositioning": "fixed",
        "topicOverlapping": "overlap",
        "coreVersion": "2.100.0",
        "rootTopic": root_topic,
    }
    if relationships:
        sheet["relationships"] = [
            r.to_dict(f"relationship_{i}") for i, r in enumerate(relationships)
        ]
    if theme:
        if theme not in THEMES:
            raise ValidationError(
                f"未知主题 '{theme}'，可选值: {THEME_NAMES}"
            )
        sheet["theme"] = {"id": THEMES[theme]["id"]}
    return sheet


# ============================================================
# Metadata / Manifest builders
# ============================================================
def _build_metadata_json(active_sheet_id):
    return {
        "modifier": "",
        "dataStructureVersion": "2",
        "creator": {"name": "WorkBuddy"},
        "layoutEngineVersion": "3",
        "activeSheetId": active_sheet_id
    }


def _build_manifest_json(extra_entries=None):
    """
    Build manifest.json. extra_entries is a dict of {path: media-type}
    for additional files like theme.json and resources/*.
    """
    entries = {
        "content.json": {"media-type": "application/json"},
        "metadata.json": {"media-type": "application/json"},
        "manifest.json": {"media-type": "application/json"}
    }
    if extra_entries:
        for path, mtype in extra_entries.items():
            entries[path] = {"media-type": mtype}
    return {"file-entries": entries}


def _count_nodes(node):
    """Count total topic nodes in a topic tree (incl. root)."""
    cnt = 1
    if 'children' in node:
        for child in node['children'].get('attached', []):
            cnt += _count_nodes(child)
        for child in node['children'].get('detached', []):
            cnt += _count_nodes(child)
        for child in node['children'].get('summary', []):
            cnt += _count_nodes(child)
    return cnt


# ============================================================
# Image collection — walk tree, gather _image_file refs (P2)
# ============================================================
def _collect_images(node, path, errors, collected):
    """
    Walk a topic tree, collect image references.
    collected: dict mapping resource_name -> local_path
    errors:   list to append validation errors to
    """
    img_file = node.get("_image_file")
    if img_file:
        # Validate file exists
        if not os.path.isfile(img_file):
            errors.append(f"{path}: 图片文件不存在 '{img_file}'")
        else:
            src = node.get("image", {}).get("src", "")
            # resource_name is the part after xap:resources/
            rname = src.replace("xap:resources/", "") if src else ""
            if rname:
                collected[rname] = img_file

    children_attached = node.get("children", {}).get("attached", [])
    for i, child in enumerate(children_attached):
        _collect_images(child, f"{path} > child[{i}]", errors, collected)
    for i, child in enumerate(node.get("children", {}).get("detached", [])):
        _collect_images(child, f"{path} > detached[{i}]", errors, collected)


def _strip_internal_fields(node):
    """Remove _image_file from all nodes in the tree (in place)."""
    node.pop("_image_file", None)
    for child in node.get("children", {}).get("attached", []):
        _strip_internal_fields(child)
    for child in node.get("children", {}).get("detached", []):
        _strip_internal_fields(child)


# ============================================================
# Deep validation (P1 + P2 extensions)
# ============================================================
def _validate(sheets):
    """
    Validate a list of sheet dicts. Returns (errors, warnings).
    Paths look like: sheet[0].root > child[1] > child[0]
    """
    errors = []
    warnings = []
    seen_topic_ids = {}   # id -> first path

    def _walk(node, path):
        nid = node.get("id")
        if not nid:
            errors.append(f"{path}: 节点缺少 id 字段")
        else:
            if nid in seen_topic_ids:
                errors.append(
                    f"重复 ID '{nid}'：{path}（首次出现于 {seen_topic_ids[nid]}）"
                )
            else:
                seen_topic_ids[nid] = path

        # Boundary range check
        children_attached = node.get("children", {}).get("attached", [])
        n = len(children_attached)
        for b in node.get("boundaries", []):
            rng = b.get("range", "()").strip("()").split(",")
            try:
                s, e = int(rng[0]), int(rng[1])
            except (ValueError, IndexError):
                errors.append(f"{path}: Boundary range 格式错误 '{b.get('range')}'")
                continue
            if s < 0 or e < 0 or s > e:
                errors.append(f"{path}: Boundary range 非法 ({s},{e})")
            elif n == 0:
                errors.append(f"{path}: Boundary({s},{e}) 但无子节点")
            elif e >= n:
                errors.append(
                    f"{path}: Boundary 越界 ({s},{e})，子节点数={n}"
                )

        # Summary range check
        for sm in node.get("summaries", []):
            rng = sm.get("range", "()").strip("()").split(",")
            try:
                s, e = int(rng[0]), int(rng[1])
            except (ValueError, IndexError):
                errors.append(f"{path}: Summary range 格式错误")
                continue
            if n == 0:
                errors.append(f"{path}: Summary({s},{e}) 但无子节点")
            elif not (0 <= s <= e < n):
                errors.append(
                    f"{path}: Summary 越界 ({s},{e})，子节点数={n}"
                )

        # Markers sanity
        for m in node.get("markers", []):
            mid = m.get("markerId", "")
            if not mid:
                warnings.append(f"{path}: 空 markerId")

        # Hyperlink sanity
        hl = node.get("hyperlink")
        if hl and not isinstance(hl, str):
            warnings.append(f"{path}: hyperlink 不是字符串")

        # Recurse
        for i, child in enumerate(children_attached):
            _walk(child, f"{path} > child[{i}]")
        for i, child in enumerate(node.get("children", {}).get("detached", [])):
            _walk(child, f"{path} > detached[{i}]")

    for si, sheet in enumerate(sheets):
        root = sheet.get("rootTopic")
        if not root:
            errors.append(f"sheet[{si}] 缺少 rootTopic")
            continue
        _walk(root, f"sheet[{si}].root")

        # Relationship references (check against ids seen IN THIS SHEET only)
        sheet_ids = set()
        _collect_ids(root, sheet_ids)
        for ri, rel in enumerate(sheet.get("relationships", [])):
            rpath = f"sheet[{si}].relationship[{ri}]"
            e1, e2 = rel.get("end1Id"), rel.get("end2Id")
            if e1 not in sheet_ids:
                errors.append(f"{rpath}: end1Id '{e1}' 在本 sheet 中不存在（悬空关系线）")
            if e2 not in sheet_ids:
                errors.append(f"{rpath}: end2Id '{e2}' 在本 sheet 中不存在（悬空关系线）")
            if e1 == e2:
                errors.append(f"{rpath}: 关系线两端指向同一节点 '{e1}'")

        # Theme validation (P2)
        theme_ref = sheet.get("theme")
        if theme_ref:
            tid = theme_ref.get("id", "")
            if not any(t["id"] == tid for t in THEMES.values()):
                errors.append(f"sheet[{si}]: 主题 id '{tid}' 不在内置主题中")

        # Image collection + validation (P2)
        collected = {}
        _collect_images(root, f"sheet[{si}].root", errors, collected)

    # Sheet id uniqueness
    sheet_ids_list = [s.get("id") for s in sheets]
    if len(set(sheet_ids_list)) != len(sheet_ids_list):
        errors.append("sheet id 不唯一：" + ", ".join(sheet_ids_list))

    return errors, warnings


def _collect_ids(node, acc):
    """Collect all topic ids reachable from a node into acc set."""
    nid = node.get("id")
    if nid:
        acc.add(nid)
    for child in node.get("children", {}).get("attached", []):
        _collect_ids(child, acc)
    for child in node.get("children", {}).get("detached", []):
        _collect_ids(child, acc)
    for child in node.get("children", {}).get("summary", []):
        _collect_ids(child, acc)


# ============================================================
# Internal: write sheets to .xmind with validation + theme + images
# ============================================================
def _generate_from_sheets(sheets, output_path, verbose=True):
    # Deep validation first
    errors, warnings = _validate(sheets)
    if errors:
        msg = "生成失败，校验发现以下问题：\n  - " + "\n  - ".join(errors)
        raise ValidationError(msg)
    if verbose:
        for w in warnings:
            print(f"  ⚠ {w}")

    active_id = sheets[0]["id"]

    # --- Collect images from all sheets (P2) ---
    all_images = {}  # resource_name -> local_path
    for si, sheet in enumerate(sheets):
        sheet_images = {}
        _collect_images(sheet["rootTopic"], f"sheet[{si}].root", [], sheet_images)
        all_images.update(sheet_images)

    # --- Collect themes used (P2) ---
    used_theme_ids = set()
    used_themes = []
    for sheet in sheets:
        tref = sheet.get("theme")
        if tref:
            tid = tref.get("id")
            if tid and tid not in used_theme_ids:
                for tname, tobj in THEMES.items():
                    if tobj["id"] == tid:
                        used_themes.append(tobj)
                        used_theme_ids.add(tid)
                        break

    # --- Strip internal fields before serialization ---
    for sheet in sheets:
        _strip_internal_fields(sheet["rootTopic"])

    # --- Build manifest extra entries ---
    extra_manifest = {}
    if used_themes:
        extra_manifest["theme.json"] = "application/json"
    for rname in all_images:
        ext = os.path.splitext(rname)[1].lstrip(".").lower()
        if ext in ("png", "jpg", "jpeg", "gif", "svg", "bmp", "webp"):
            mtype = f"image/{ext}" if ext != "jpg" else "image/jpeg"
        else:
            mtype = "application/octet-stream"
        extra_manifest[f"resources/{rname}"] = mtype

    # --- Write the .xmind (zip) ---
    with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        zf.writestr('content.json',
                    json.dumps(sheets, ensure_ascii=False, indent=2))
        zf.writestr('metadata.json',
                    json.dumps(_build_metadata_json(active_id),
                               ensure_ascii=False, indent=2))
        zf.writestr('manifest.json',
                    json.dumps(_build_manifest_json(extra_manifest),
                               ensure_ascii=False, indent=2))
        if used_themes:
            zf.writestr('theme.json',
                        json.dumps(used_themes, ensure_ascii=False, indent=2))
        for rname, local_path in all_images.items():
            with open(local_path, 'rb') as f:
                zf.writestr(f'resources/{rname}', f.read())

    # --- Structural re-verify (file integrity) ---
    with zipfile.ZipFile(output_path, 'r') as z:
        names = z.namelist()
        assert "content.json" in names, "缺 content.json"
        assert "metadata.json" in names, "缺 metadata.json"
        assert "manifest.json" in names, "缺 manifest.json"
        if used_themes:
            assert "theme.json" in names, "缺 theme.json"
        data = json.loads(z.read('content.json'))
        assert len(data) == len(sheets), "sheet 数量不一致"
        assert 'rootTopic' in data[0], "首 sheet 缺 rootTopic"
        meta = json.loads(z.read('metadata.json'))
        assert meta['activeSheetId'] == data[0]['id'], "activeSheetId 不匹配"
        # Verify images are in the zip
        for rname in all_images:
            assert f"resources/{rname}" in names, f"缺 resources/{rname}"

    size = os.path.getsize(output_path)
    total_nodes = sum(_count_nodes(s['rootTopic']) for s in sheets)
    rel_count = sum(len(s.get('relationships', [])) for s in sheets)

    if verbose:
        print(f"  生成文件:  {output_path} ({size} bytes)")
        print(f"  画布数:    {len(sheets)}")
        for i, s in enumerate(sheets):
            nc = _count_nodes(s['rootTopic'])
            rc = len(s.get('relationships', []))
            tn = s.get('theme', {}).get('id', '-')
            print(f"    [{i}] {s['title']}  节点={nc}  关系线={rc}  主题={tn}")
        print(f"  总节点:    {total_nodes}")
        print(f"  总关系线:  {rel_count}")
        if used_themes:
            print(f"  主题数:    {len(used_themes)}")
        if all_images:
            print(f"  内嵌图片:  {len(all_images)}")
        print(f"  校验:      通过")

    return {"path": output_path, "sheets": len(sheets),
            "nodes": total_nodes, "relationships": rel_count,
            "themes": len(used_themes), "images": len(all_images),
            "size": size}


# ============================================================
# generate() — single sheet (v3-compatible + relationships + theme)
# ============================================================
def generate(root_topic, output_path="output.xmind",
             sheet_title="Mind Map", sheet_id="sheet_001",
             relationships=None, theme=None, verbose=True):
    """
    Generate a single-sheet .xmind file. Drop-in replacement for v3 generate().

    relationships : list of Relationship objects (P0).
    theme         : str — theme name "classic"/"dark"/"colorful"/"minimal" (P2).
                    None = no theme (XMind default styling).

    Returns: dict with path/sheets/nodes/relationships/themes/images/size
    Raises:  ValidationError — if deep validation fails.
    """
    sheet = build_sheet(sheet_id, sheet_title, root_topic,
                        relationships=relationships, theme=theme)
    return _generate_from_sheets([sheet], output_path, verbose)


# ============================================================
# generate_multi() — multi-sheet (P1) + theme support (P2)
# ============================================================
def generate_multi(sheets, output_path="output.xmind", verbose=True):
    """
    Generate a multi-sheet .xmind file from a list of build_sheet() results.
    Each sheet may carry its own theme via build_sheet(..., theme="dark").
    """
    if not sheets:
        raise ValueError("sheets 不能为空")
    return _generate_from_sheets(sheets, output_path, verbose)


# ============================================================
# Legacy support — direct run with placeholder content
# ============================================================
def _build_content_json():
    """Placeholder content demonstrating P0 + P1 + P2 features."""
    a = T("概念A", markers=[Markers.FLAG_RED, Markers.PRIORITY_1],
          notes="A 是入口")
    b = T("概念B", hyperlink="https://example.org")
    root = T("中心主题", [
        T("分支一", [a, b], structure_class=CLOCKWISE),
        T("分支二", [
            Rich([("作用: ", True), ("服务入口", False)]),
        ], label="重点"),
    ], structure_class=CLOCKWISE)
    rels = [Relationship(a, b, "互为反例")]
    return root, "思维导图标题", "sheet_001", rels


if __name__ == '__main__':
    root, title, sid, rels = _build_content_json()
    output = sys.argv[1] if len(sys.argv) > 1 else "output.xmind"
    generate(root, output_path=output, sheet_title=title,
             sheet_id=sid, relationships=rels, theme="classic")
