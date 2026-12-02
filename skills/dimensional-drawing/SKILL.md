---
name: dimensional-drawing
description: 为 3D 打印件、CNC/钣金件或装配体生成 Apple 风格工程尺寸图（第三角投影、mm、全中文标注、变量表、BOM、[TBD] 备注），输出单文件离线 HTML 与 PNG 时使用。含可直接运行的 Python 渲染模板与范例。
---

# Apple 风格工程尺寸图（Dimensional Drawing）

用一套数据驱动模板生成 Apple 风格工程尺寸图：单文件离线 HTML + 无头 Chrome 渲染 PNG。版式与项目数据完全分离，单位 **mm**，**第三角投影**，全中文标注。

版式规范参照开源项目 [enesozturk/dimensional-drawing](https://github.com/enesozturk/dimensional-drawing)（`skills/dimensional-drawing/SKILL.md`）。

## 适用场景

- 为 3D 打印件、CNC/钣金件、装配体输出规范的工程尺寸图（平面/剖面/正立面/爆炸图/细节放大 + 变量表 + BOM + 待确认项）。
- 确保图纸上的每一个数字都来自单一数据源（`model.py` 或校验 JSON），杜绝手填错数。

---

## 一、环境安装

需要 Python 3.12+（自带 `tomllib`）与无头 Chrome / Chromium：

```bash
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install shapely trimesh pillow numpy
```

另外需要安装：
- **Google Chrome 或 Chromium**（用于无头截图生成 PNG）
- **Noto Sans CJK 中文字体**（西文字体 Arimo 已随本目录 `fonts/` 分发，SIL OFL 1.1，无需另装）

macOS 参考：
```bash
brew install --cask google-chrome font-noto-sans-cjk
```

Debian / Ubuntu 参考：
```bash
sudo apt-get install -y fonts-noto-cjk fonts-liberation
# 并安装 google-chrome-stable 或 chromium
```

### 冒烟验证

装完后在当前 skill 目录运行：

```bash
python3 tests/smoke.py
```

输出 `smoke.html` 和 `smoke.png` 且无报错即表示环境就绪。

---

## 二、目录结构

| 路径 | 职责 |
|---|---|
| `render.py` | 命令行入口，读取 `data.toml` 输出 `.html` 和 `.png` |
| `sheet.css` | 统一字体栈、线型、标题栏、参数条与页脚样式 |
| `fonts/Arimo-*.ttf` | 随模板分发的 Arimo 可变字体（SIL OFL 1.1） |
| `dimdraw/primitives.py` | 绘图原语：`dimH` / `dimV` / `callout` / `vtitle` / 剖面 `sect` / 轮廓 `silhouette` |
| `dimdraw/sheet.py` | `Sheet` 画布、变量表、BOM、NOTES、HTML 包装与 Chrome 截图 |
| `dimdraw/data.py` | 读取 TOML 并对 `{表达式}` 按 `model.py` 与校验报告自动求值 |
| `tests/smoke.py` | 不依赖网格的最小冒烟测试 |
| `examples/vent-003.1/` | 完整范例（含 `data.toml`、`views.py`、`cad/model.py` 与参考效果图 `reference/`） |

---

## 三、使用步骤

### 1. 试跑自带范例

```bash
python3 render.py examples/vent-003.1/data.toml --out examples/vent-003.1/out
```

会在 `examples/vent-003.1/out/` 下生成单文件 HTML 与 PNG，可对照 `examples/vent-003.1/reference/cabinet-top-vent-v3.1-dimdraw.png` 核验效果。

### 2. 为新项目出图

1. 复制 `examples/vent-003.1/` 作为起点，或新建 `data.toml` 与 `views.py`。
2. 在 `data.toml` 填写图纸元数据、关键参数条、变量表、BOM、NOTES：
   - `[meta]`：`title_zh` / `title_en`、`dwg_no`、`rev`、`date`、`units`（默认 `mm · 3rd angle`）、`source`、`description`、`footer_left` / `footer_right`、`chrome_window`（默认 `[1800, 2070]`）。
   - `[sheet]`：SVG 宽高、`aria`。
   - `[paths]`：`model`、`report`（如 `interference.json`）、`meshes`、`views`、`mesh_names`、`html_name`（相对 `data.toml` 目录）。
   - `key_figures`：标题栏下方的关键参数条，`[[标签, 值], ...]`。
   - `variables`：三列变量表（代号、说明、来源）。
   - `bom`：四列零件清单（序号、名称、数量、材料）。
   - `notes`：待确认项与工艺备注列表。
   - 字符串中支持 `{表达式}` 或 `{表达式:格式}`，在 `M`（`model.py`）、`R`（校验报告 JSON）、`cl` / `fl` / `pr` 上下文中自动求值；缺字段或结果为 `None` 直接报错，绝不静默填数。
3. 在 `views.py` 中实现 `draw_views(w, M, mesh, ctx=None)`：
   - `dimH(xa, xb, y, ya, yb, label)` / `dimV(...)`：水平/竖直标注（短尺寸自动切换外箭头）。
   - `callout(px, py, ex, ey, label)`：引线注释。
   - `vtitle(x, y, 标题, 副标题)`：视图标题与比例（如 `SCALE 1.85:1`）。
   - `sect(mesh, normal, origin, axes)` / `silhouette(mesh, axes)`：从装配网格直接提取剖面与投影轮廓。
   - 线型 class：`obj`（可见轮廓）、`slot` / `ph` / `cl`（虚线/中心线）、`cut`（剖切线）、填充 `HATCH` / `CUT` / `CUT2`。
4. 渲染输出：
   ```bash
   python3 render.py <项目/data.toml> --out <输出目录>
   ```
   可选参数：`--model`、`--report`、`--meshes`、`--views` 覆盖数据文件里的路径；`--no-fonts` 关闭 Arimo 字体嵌入（一般不建议关闭）。
5. **出图必检**：亲自打开生成的 PNG，核对文字不重叠、不被裁切、中文正常渲染、所有数字与模型实测一致。

---

## 四、[TBD] 与数据源硬规则

- **不得编造尺寸**：未实测、官方未公布或尚未试打验证的尺寸，在变量表、尺寸标注与 NOTES 中原样写 **`[TBD]`** 或 **`[未核实]`**，不得用“常见值”冒充实测。
- **标明来源**：变量表第三列必须标清来源（如 `实测`、`官方`、`设计`、`CAD 实测`、`假设 [TBD]`）。
- **汇总待确认项**：所有 `[TBD]` 项必须同时汇总进 `NOTES · 待确认 [TBD]`，便于交付前一眼扫完。
- **页脚声明**：保留「勿按屏幕量取」提示；图上严禁出现密钥、令牌或个人隐私信息。
