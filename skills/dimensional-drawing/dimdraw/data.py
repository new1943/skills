"""读取图纸数据文件（TOML），并把 {表达式} 用 model.py / 实测报告里的值填上。

未定尺寸不得在这里编造：数据里没有的字段会报错；要暂缺就在原文写 [TBD]。
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
import tomllib
from pathlib import Path

# {expr} 或 {expr:fmt}，表达式只读上下文里的名字（M / R / cl / fl / pr / OV 等）
_FIELD = re.compile(r"\{([^{}]+?)(?::([^{}]+))?\}")
_SAFE = {
    "abs": abs, "min": min, "max": max, "round": round, "len": len,
    "float": float, "int": int, "str": str,
    "True": True, "False": False, "None": None,
}


def load_drawing(path):
    """读 TOML 图纸数据，返回 dict。"""
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"找不到图纸数据文件: {p}")
    with p.open("rb") as f:
        data = tomllib.load(f)
    if "meta" not in data:
        raise ValueError(f"{p} 缺少 [meta]（title_zh / dwg_no / rev / date 等）")
    return data


def import_model(model_path):
    """按路径加载 model.py。"""
    p = Path(model_path).resolve()
    if not p.is_file():
        raise FileNotFoundError(f"找不到 model.py: {p}")
    name = f"_dimdraw_model_{p.stem}_{abs(hash(str(p)))}"
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    parent = str(p.parent)
    prev = list(sys.path)
    if parent not in sys.path:
        sys.path.insert(0, parent)
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path[:] = prev
    return mod


def bind_context(model=None, report=None, extra=None):
    """组装插值上下文。model 是模块，report 是 interference.json 一类的 dict。"""
    ctx = {}
    if model is not None:
        ctx["M"] = model
    if report is not None:
        ctx["R"] = report
        if "clearance" in report:
            ctx["cl"] = report["clearance"]
        if "flow" in report:
            ctx["fl"] = report["flow"]
        if "print" in report:
            ctx["pr"] = report["print"]
            try:
                ctx["OV"] = report["print"]["duct"]["overhang"]["loft_all"]["max_deg"]
            except (KeyError, TypeError):
                pass
    if extra:
        ctx.update(extra)
    return ctx


def interpolate(value, ctx):
    """把字符串里的 {表达式:格式} 换成数值。非字符串原样返回。缺名字则报错，不编造。"""
    if isinstance(value, list):
        return [interpolate(v, ctx) for v in value]
    if isinstance(value, tuple):
        return tuple(interpolate(v, ctx) for v in value)
    if isinstance(value, dict):
        return {k: interpolate(v, ctx) for k, v in value.items()}
    if not isinstance(value, str) or "{" not in value:
        return value

    def repl(m):
        expr, fmt = m.group(1).strip(), m.group(2)
        try:
            val = eval(expr, {"__builtins__": _SAFE}, ctx)  # 仅本地图纸数据
        except NameError as e:
            raise ValueError(
                f"图纸数据引用了未知名 {e!s}。尺寸必须来自 model.py 或实测报告；"
                f"未定则在原文写 [TBD]，不得编造。表达式: {{{expr}}}"
            ) from e
        except Exception as e:
            raise ValueError(f"图纸数据表达式求值失败 {{{expr}}}: {e}") from e
        if val is None:
            raise ValueError(
                f"表达式 {{{expr}}} 结果为 None。未定尺寸请直接写 [TBD]，不要用空值填充。"
            )
        return format(val, fmt) if fmt else str(val)

    return _FIELD.sub(repl, value)


def resolve(data, ctx):
    """对 data 里会显示的字段做插值，返回新 dict（不改原件）。"""
    out = dict(data)
    for key in ("meta", "key_figures", "variables", "bom", "notes"):
        if key in out:
            out[key] = interpolate(out[key], ctx)
    return out


def load_report(path):
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"找不到实测报告: {p}")
    with p.open() as f:
        return json.load(f)
