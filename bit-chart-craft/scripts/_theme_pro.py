# -*- coding: utf-8 -*-
"""可配置主题层（bit-chart-craft PRO 专属）。

在 _editorial_theme.py 的编辑式视觉契约之上，提供：
  - apply_palette(name)：一键切换预设色板（8 套内置）
  - Palette.from_dict()：用户自定义色板（收入版解锁）
  - apply_palette_dict()：不改脚本，直接在运行时注入自定义色

用法（脚本顶部替换 import）：
    from _theme_pro import apply_palette
    apply_palette('emerald')     # 在 import _editorial_theme 之后调用一次

色板定义了 6 个核心槽位：FOCUS / FOCUS_SOFT / BEAR / ACCENT / BG_TINT / INK。
其余槽位（灰阶体系）保持契约默认，保证"数值直标、无图例、白纸面"不破。
"""
import os, json
from pathlib import Path

# 预设色板：name -> dict(slot -> hex)
PRESETS = {
    'default':   dict(FOCUS='#1F3A93', FOCUS_SOFT='#4A63C8', BEAR='#8C2F26', ACCENT='#EC8C1C', BG_TINT='#FFFFFF', INK='#1A1A1A'),
    'emerald':   dict(FOCUS='#0B6E4F', FOCUS_SOFT='#3A9B7A', BEAR='#A04030', ACCENT='#D9A404', BG_TINT='#F3FAF7', INK='#14231D'),
    'crimson':   dict(FOCUS='#8C1C2C', FOCUS_SOFT='#C04A58', BEAR='#1F3A93', ACCENT='#E0A83A', BG_TINT='#FDF5F5', INK='#231417'),
    'slate':     dict(FOCUS='#37474F', FOCUS_SOFT='#6B8A96', BEAR='#9A4A2F', ACCENT='#4A8FBF', BG_TINT='#F5F7F8', INK='#1C2226'),
    'royal':     dict(FOCUS='#4A2A8A', FOCUS_SOFT='#7B5FC0', BEAR='#A04030', ACCENT='#D9A404', BG_TINT='#F7F4FC', INK='#1C1430'),
    'amber':     dict(FOCUS='#8A5A00', FOCUS_SOFT='#C08A2A', BEAR='#8C1C2C', ACCENT='#2A6A8A', BG_TINT='#FDFAF2', INK='#241C10'),
    'teal':      dict(FOCUS='#0A5A66', FOCUS_SOFT='#3A8A96', BEAR='#8C1C2C', ACCENT='#E0A83A', BG_TINT='#F2FAFB', INK='#122326'),
    'mono':      dict(FOCUS='#2A2A2A', FOCUS_SOFT='#6A6A6A', BEAR='#4A4A4A', ACCENT='#1A1A1A', BG_TINT='#FAFAFA', INK='#111111'),
}

def _slot_map():
    """返回 slot 名 -> _editorial_theme 模块内变量名的映射。"""
    return {'FOCUS':'FOCUS','FOCUS_SOFT':'FOCUS_SOFT','BEAR':'BEAR',
            'ACCENT':'ACCENT','BG_TINT':'PAPER','INK':'INK'}

def apply_palette(name):
    """按名字切换预设色板，改写 _editorial_theme 模块级变量。

    必须在 import _editorial_theme 之后、绘图之前调用一次。
    未知名抛 ValueError，列出可用名。
    """
    import _editorial_theme as T
    if name not in PRESETS:
        raise ValueError(f'unknown palette {name!r}; available: {sorted(PRESETS)}')
    p = PRESETS[name]
    m = _slot_map()
    for slot, var in m.items():
        setattr(T, var, p[slot])
    # BULL 跟随 FOCUS（契约：乐观侧=焦点色）
    T.BULL = p['FOCUS']
    return p

def apply_palette_dict(d):
    """注入自定义色板。d 是 {slot: hex}，至少含 FOCUS。

    支持从文件读：apply_palette_dict(json.load(open('my_palette.json')))
    未知 slot 忽略；缺省 slot 用 default 预设补齐。
    """
    base = dict(PRESETS['default'])
    base.update({k: v for k, v in d.items() if k in _slot_map()})
    import _editorial_theme as T
    m = _slot_map()
    for slot, var in m.items():
        if slot in base:
            setattr(T, var, base[slot])
    T.BULL = base['FOCUS']
    return base

def load_palette_file(path):
    """从 JSON 文件加载自定义色板并应用。返回生效的色板 dict。"""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f'palette file not found: {path}')
    return apply_palette_dict(json.loads(p.read_text(encoding='utf-8')))
