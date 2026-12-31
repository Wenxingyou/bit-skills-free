# -*- coding: utf-8 -*-
"""分页片段 → 单文件离线会动 HTML 确定性拼装器（纯标准库）。

用途：替代「单文件巨型 Python 三引号字符串 + re.sub 正则替换模板」的高返工模式。
每个分页片段（slide fragment）只写某一页 <section class="slide"> 内部的 HTML，外层 <section> 由本脚本统一生成。
改某一页时只 Read/Edit 对应的 sNN.html 片段，然后重跑本脚本（秒级），绝不整文件重写或用正则改 Python 源码。

CLI：
  # 1) 初始化一个可直接拼装的最小工程目录（不覆盖已有文件，除非 --force）
  python -X utf8 assemble_deck.py init --dir "<工作目录>/_work/deck" --title "项目会动纪要"

  # 2) 编辑 parts/s01.html、s02.html ... 与 parts/deck.js、deck_manifest.json 后拼装
  python -X utf8 assemble_deck.py build "<工作目录>/_work/deck/deck_manifest.json"
  python -X utf8 assemble_deck.py build "<manifest路径>" --check-only   # 只校验与统计，不写 HTML

manifest 字段（路径均相对 manifest 所在目录解析）：
  title: 页面标题；output: 输出 HTML 相对路径；theme: t1/t2/t3/t4（默认 t1）
  slide_files: ["parts/s01.html", ...]（只含 slide 内部 HTML，顺序即页序，自动赋 id="s1".."sN"）
  slide_extra_classes: {"1": "cover"}（可选，给第 N 页加 class）
  css_files: ["parts/extra.css"]（可选，追加在默认基础样式之后，同优先级后者覆盖前者）
  media: {"img_p3": "assets/p3.jpg", "vid_1": "assets/clip1.mp4"}（可选；每个文件 base64 只在成品中出现一次）
      片段中引用方式：
        图片：<img data-mkey="img_p3" class="frame-img" alt="BP 原页">
        视频弹窗按钮：<button data-vid="vid_1">播放原片 12:30</button>
        原声按钮：<button data-clip="aud_1">原声 12:30–13:05</button>
        原页大图弹层：<button data-open-frame="img_p3">查看原页大图</button>
  echarts: true/false（默认 true：内联 assets/echarts.min.js 独立 <script> 块）
  js_files: ["parts/deck.js"]（业务 JS，每个文件独立一个 <script> 块，单块必须 <200KB，保证 lint 全覆盖）
  lib_files: []（可选第三方库 JS，各自独立 <script> 块，放在业务 JS 之前）
"""
import argparse
import base64
import json
import mimetypes
import os
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_DIR = HERE.parent
ASSETS = SKILL_DIR / "assets"

DEFAULT_MAX_BUSINESS_JS = 200 * 1024  # 200 KB：reader_facing_lint 对 >200KB 非库块会跳过并报 WARN
MEDIA_KEY_RE = re.compile(r'\bdata-(?:mkey|vid|clip|audio|open-frame)\s*=\s*["\']([^"\']+)["\']')
SLIDE_CLASS_RE = re.compile(r'class\s*=\s*["\'][^"\']*\bslide\b', re.I)
EXTERNAL_RES_RE = re.compile(r'(?:src|href)\s*=\s*["\']https?://', re.I)

MIME_MAP = {
    ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png", ".webp": "image/webp",
    ".gif": "image/gif", ".svg": "image/svg+xml", ".mp4": "video/mp4", ".webm": "video/webm",
    ".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".wav": "audio/wav",
}


def _rel_path(base: Path, p: str) -> Path:
    q = Path(p)
    return q.resolve() if q.is_absolute() else (base / q).resolve()


def _esc_script(js_text: str) -> str:
    # 防 JS 字符串中的 </script> 提前闭合标签；不改动任何页面 HTML 结构
    return re.sub(r"</script", r"<\\/script", js_text, flags=re.I)


def _mime_for(p: Path) -> str:
    ext = p.suffix.lower()
    if ext in MIME_MAP:
        return MIME_MAP[ext]
    return mimetypes.guess_type(str(p))[0] or "application/octet-stream"


def build_from_manifest(manifest_path: str, check_only=False):
    mp = Path(manifest_path).resolve()
    errors = []
    warnings = []
    if not mp.is_file():
        return {"ok": False, "errors": ["manifest 不存在: %s" % mp]}, 2
    try:
        mf = json.loads(mp.read_text(encoding="utf-8"))
    except Exception as e:
        return {"ok": False, "errors": ["manifest JSON 解析失败: %s" % e]}, 2

    base = mp.parent
    title = str(mf.get("title") or "会动演示文稿")
    theme = str(mf.get("theme") or "t1")
    if theme not in ("t1", "t2", "t3", "t4"):
        errors.append("theme 须为 t1/t2/t3/t4，当前为 %r" % theme)
    lang = str(mf.get("lang") or "zh")
    max_bjs = int(mf.get("business_js_max_bytes") or DEFAULT_MAX_BUSINESS_JS)

    # 1. CSS 汇总（默认 base CSS + 自定义 css_files）
    css_parts = []
    base_css_p = ASSETS / "deck_base.css"
    if not base_css_p.is_file():
        errors.append("缺少内置样式文件: %s" % base_css_p)
    else:
        css_parts.append(base_css_p.read_text(encoding="utf-8"))

    custom_css_parts = []
    for rel in mf.get("css_files") or []:
        p = _rel_path(base, rel)
        if not p.is_file():
            errors.append("css_files 文件不存在: %s" % p)
            continue
        txt = p.read_text(encoding="utf-8")
        custom_css_parts.append("/* ---- %s ---- */\n%s" % (rel, txt))
    all_css_for_target_check = "\n".join(css_parts + custom_css_parts)
    if ":target" in all_css_for_target_check:
        errors.append("CSS 含 :target 选择器：单轨显隐只允许 .active，必须删除 :target 规则")
    css_all = "\n".join(css_parts + custom_css_parts)

    # 2. 分页片段（只作只读校验与拼接，不改写片段内部 HTML）
    slide_files = mf.get("slide_files") or []
    if not slide_files:
        errors.append("slide_files 为空：至少需要 1 个分页片段文件")
    extra_cls_map = mf.get("slide_extra_classes") or {}
    slide_sections = []
    all_frag_text = []
    for idx, rel in enumerate(slide_files, start=1):
        p = _rel_path(base, rel)
        if not p.is_file():
            errors.append("分页片段不存在（第 %d 页）: %s" % (idx, p))
            continue
        frag = p.read_text(encoding="utf-8").strip()
        if not frag:
            errors.append("分页片段为空（第 %d 页）: %s" % (idx, p))
            continue
        low = frag.lower()
        if "<!doctype" in low or "<html" in low or "<body" in low:
            errors.append("片段 %s 含完整 HTML 文档标签：slide_files 只写该页内部 HTML，不要写 <html>/<body>" % rel)
        if SLIDE_CLASS_RE.search(frag):
            errors.append("片段 %s 自带 class=slide 外层容器：请只写 slide 内部内容，外层 <section class=\"slide\" id=\"sN\"> 由拼装器生成" % rel)
        if EXTERNAL_RES_RE.search(frag):
            errors.append("片段 %s 引用了在线 http(s) 资源：成品必须离线单文件，图片请走 media + data-mkey" % rel)
        all_frag_text.append(frag)
        ec = str(extra_cls_map.get(str(idx), "") or extra_cls_map.get(idx, "") or "").strip()
        cls = ("slide " + ec).strip()
        slide_sections.append('<section class="%s" id="s%d">\n%s\n</section>' % (cls, idx, frag))

    # 3. 媒体单份 base64 驻留与引用键核对
    media_map = mf.get("media") or {}
    media_b64_dict = {}
    seen_payload_owner = {}
    for key, rel in media_map.items():
        p = _rel_path(base, str(rel))
        if not p.is_file():
            errors.append("media[%r] 文件不存在: %s" % (key, p))
            continue
        raw = p.read_bytes()
        b64 = base64.b64encode(raw).decode("ascii")
        if b64 in seen_payload_owner:
            errors.append("media[%r] 与 media[%r] 内容完全相同：同一媒体只配一个 key，多处引用复用该 key 以控制体积"
                          % (key, seen_payload_owner[b64]))
            continue
        seen_payload_owner[b64] = key
        media_b64_dict[str(key)] = "data:%s;base64,%s" % (_mime_for(p), b64)

    # 去掉 HTML 注释与 <code> 示例片段后再统计媒体 key 引用，避免文档示例误报缺失
    scan_frag_text = re.sub(r"<!--.*?-->", "", "\n".join(all_frag_text), flags=re.S)
    scan_frag_text = re.sub(r"<code\b[^>]*>.*?</code>", "", scan_frag_text, flags=re.I | re.S)
    referenced_keys = set(MEDIA_KEY_RE.findall(scan_frag_text))
    missing_keys = sorted(k for k in referenced_keys if k not in media_b64_dict)
    if missing_keys:
        errors.append("片段引用了未在 manifest.media 中配置的媒体 key: %s" % ", ".join(missing_keys))
    unused_keys = sorted(k for k in media_b64_dict if k not in referenced_keys)
    if unused_keys:
        warnings.append("以下 media key 未被片段直接引用（若由 JS 动态使用可忽略；否则建议移除以减小体积）: %s" % ", ".join(unused_keys))

    # 4. JS 分块（库 / 媒体 / 运行时 / 业务 JS 各自独立 <script>）
    script_blocks_html = []
    if mf.get("echarts", True):
        ec_p = ASSETS / "echarts.min.js"
        if not ec_p.is_file():
            errors.append("缺少内置 echarts.min.js: %s" % ec_p)
        else:
            script_blocks_html.append("<script>\n%s\n</script>" % _esc_script(ec_p.read_text(encoding="utf-8")))

    for rel in mf.get("lib_files") or []:
        p = _rel_path(base, rel)
        if not p.is_file():
            errors.append("lib_files 文件不存在: %s" % p)
            continue
        script_blocks_html.append("<script>\n%s\n</script>" % _esc_script(p.read_text(encoding="utf-8")))

    media_json = json.dumps(media_b64_dict, ensure_ascii=False, separators=(",", ":"))
    media_script = ("window.MEDIA = %s;\n" % media_json)
    script_blocks_html.append("<script>\n%s\n</script>" % _esc_script(media_script))

    runtime_p = ASSETS / "deck_runtime.js"
    if not runtime_p.is_file():
        errors.append("缺少内置运行时 deck_runtime.js: %s" % runtime_p)
    else:
        script_blocks_html.append("<script>\n%s\n</script>" % _esc_script(runtime_p.read_text(encoding="utf-8")))

    max_biz_bytes = 0
    for rel in mf.get("js_files") or []:
        p = _rel_path(base, rel)
        if not p.is_file():
            errors.append("js_files 业务脚本不存在: %s" % p)
            continue
        raw = p.read_bytes()
        sz = len(raw)
        max_biz_bytes = max(max_biz_bytes, sz)
        if sz >= max_bjs:
            errors.append("业务 JS 文件 %s 大小 %d 字节 ≥ %d 字节上限：请按页或功能拆成多个 js 文件（各自独立 <script> 块），保证 lint 全量扫描"
                          % (rel, sz, max_bjs))
        script_blocks_html.append("<script>\n%s\n</script>" % _esc_script(raw.decode("utf-8")))

    if errors:
        return {"ok": False, "errors": errors, "warnings": warnings, "slides": len(slide_files)}, 2

    noscript_css = ("<noscript><style>html,body{overflow:auto!important}"
                    "#stage{position:static!important;transform:none!important;width:auto;height:auto}"
                    ".slide{display:flex!important;position:relative!important;visibility:visible!important;"
                    "height:720px;margin:0 auto 16px}"
                    "#dock,#sidePrev,#sideNext,#barWrap,.modal{display:none!important}</style></noscript>")

    # 导航骨架 ID 与 qa_deck_cdp.py / qa_interactions.py / deck_runtime.js 契约一致
    shell_after_stage = """
<div id="dock">
  <div class="sw-row">
    <button type="button" class="sw" data-t="t1" title="浅蓝商务"></button>
    <button type="button" class="sw" data-t="t2" title="青瓷蓝绿"></button>
    <button type="button" class="sw" data-t="t3" title="暖灰绯红"></button>
    <button type="button" class="sw" data-t="t4" title="深藏青"></button>
  </div>
  <button type="button" id="prevBtn" data-nav="prev">上一页</button>
  <span id="pg">01 / 01</span>
  <button type="button" id="nextBtn" data-nav="next">下一页</button>
  <div id="pnums" style="display:flex;gap:3px;max-width:360px;flex-wrap:wrap"></div>
</div>
<div id="barWrap"><div id="bar"></div></div>
<button type="button" class="side-nav" id="sidePrev" aria-label="上一页">◀</button>
<button type="button" class="side-nav" id="sideNext" aria-label="下一页">▶</button>

<div class="modal frame-modal" id="frameModal">
  <div class="modal-box">
    <div class="modal-head"><span>BP 原页核查（按 Esc 关闭）</span><button type="button" data-close-modal>关闭</button></div>
    <img id="frameModalImg" alt="BP 原页大图">
  </div>
</div>
<div class="modal vid-modal" id="vidModal">
  <div class="modal-box">
    <div class="modal-head"><span>原片片段回放（按 Esc 关闭并释放视频）</span><button type="button" data-close-modal>关闭</button></div>
    <video id="deckModalVideo" controls playsinline></video>
  </div>
</div>
<div class="modal audio-modal" id="audioModal">
  <div class="modal-box">
    <div class="modal-head"><span>原声片段（按 Esc 停止）</span><button type="button" data-close-modal>关闭</button></div>
    <audio id="deckModalAudio" controls></audio>
  </div>
</div>
"""

    html_doc = (
        '<!DOCTYPE html>\n<html lang="%s" data-theme="%s">\n<head>\n<meta charset="UTF-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n<title>%s</title>\n'
        "<style>\n%s\n</style>\n</head>\n<body>\n%s\n<div id=\"stage\">\n%s\n</div>\n%s\n%s\n</body>\n</html>\n"
        % (lang, theme, _html_escape_title(title), css_all, noscript_css, "\n".join(slide_sections),
           shell_after_stage, "\n".join(script_blocks_html))
    )

    # 验证每份 base64 在成品源码中恰好出现 1 次
    dup_b64 = [k for k, uri in media_b64_dict.items() if html_doc.count(uri.split(",", 1)[1]) != 1]
    if dup_b64:
        errors.append("内部校验失败：媒体 %s 的 base64 在成品中出现次数不等于 1" % ", ".join(dup_b64))
        return {"ok": False, "errors": errors, "warnings": warnings}, 2

    out_p = _rel_path(base, str(mf.get("output") or "deck.html"))
    info = {
        "ok": True,
        "check_only": bool(check_only),
        "output": str(out_p),
        "slides": len(slide_files),
        "size_bytes": len(html_doc.encode("utf-8")),
        "size_mb": round(len(html_doc.encode("utf-8")) / (1024 * 1024), 2),
        "business_js_max_bytes": max_biz_bytes,
        "script_blocks": len(script_blocks_html),
        "media_items": len(media_b64_dict),
        "duplicate_base64_payloads": 0,
        "skipped_large_scripts_expected": 0,
        "errors": [],
        "warnings": warnings,
    }
    if info["size_mb"] > 18:
        warnings.append("成品体积 %.2f MB 偏大（建议目标 8 MB 左右）：检查视频时长/码率与图片分辨率，避免浏览器预览内存过高" % info["size_mb"])

    if not check_only:
        out_p.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix="deck_build_", suffix=".html", dir=str(out_p.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
                f.write(html_doc)
            os.replace(tmp, str(out_p))
        finally:
            if os.path.exists(tmp):
                try:
                    os.unlink(tmp)
                except OSError:
                    pass
    return info, 0


def _html_escape_title(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


INIT_S01 = """<div class="kicker">PROJECT REVIEW</div>
<h1>示例标题：一句话给出核心判断</h1>
<p class="sub" style="margin-top:14px;font-size:18px">副标题写定位与范围，不重复标题结论</p>
<div class="note" style="margin-top:28px;max-width:920px">核心要点：用具体数字与结论支撑判断；来源行只写读者可查来源。</div>
<div class="src">来源：公司 BP · 管理层口述 [00:12:30–00:15:00]</div>
"""

INIT_S02 = """<div class="kicker">KEY METRICS</div>
<h2>核心指标页：左侧动态图，右侧原页旁证</h2>
<p class="sub">点击按钮切换指标，观察图表动态更新</p>
<div class="cols-64">
  <div class="card" style="display:flex;flex-direction:column">
    <div style="margin-bottom:8px"><button type="button" data-eact="metric-a" id="btnA" class="on">指标 A</button> <button type="button" data-eact="metric-b" id="btnB">指标 B</button></div>
    <div id="chartMain" class="chart" data-chart-container style="flex:1"></div>
  </div>
  <div class="card" style="display:flex;flex-direction:column;gap:10px">
    <h3>关键口径与证据</h3>
    <p>右栏放关键文字结论或 BP 原页缩略图（img 标签配 data-mkey 属性指向 media key）。</p>
    <p class="src-note" id="metricNote">当前口径：指标 A。</p>
  </div>
</div>
<div class="src">来源：公司 BP · 15:03</div>
"""

INIT_JS = """// 业务 JS 独立放在 parts/deck.js（或拆多个 js 文件写进 manifest.js_files）
(function(){
  var cur = 'A';
  var dataA = [12, 18, 25, 31];
  var dataB = [8, 14, 19, 27];
  window.makeChart('chartMain', function(){
    var p = window.palette();
    return {
      grid: {left: 48, right: 24, top: 30, bottom: 40, containLabel: true},
      tooltip: {trigger: 'axis'},
      xAxis: {type: 'category', data: ['Q1', 'Q2', 'Q3', 'Q4'], axisLabel: {color: p.muted}},
      yAxis: {type: 'value', axisLabel: {color: p.muted}, splitLine: {lineStyle: {color: p.line}}},
      series: [{type: 'bar', data: cur === 'A' ? dataA : dataB, itemStyle: {color: p.accent}, barMaxWidth: 48}]
    };
  });
  document.addEventListener('click', function(e){
    var b = e.target && e.target.closest ? e.target.closest('button[data-eact]') : null;
    if (!b) return;
    var a = b.getAttribute('data-eact');
    if (a !== 'metric-a' && a !== 'metric-b') return;
    cur = (a === 'metric-a') ? 'A' : 'B';
    document.getElementById('btnA').classList.toggle('on', cur === 'A');
    document.getElementById('btnB').classList.toggle('on', cur === 'B');
    document.getElementById('metricNote').textContent = '当前口径：指标 ' + cur + '。';
    window.deckRefreshCharts();
  });
})();
"""


def cmd_init(args):
    d = Path(args.dir).resolve()
    parts = d / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    files = {
        parts / "s01.html": INIT_S01,
        parts / "s02.html": INIT_S02,
        parts / "deck.js": INIT_JS,
        parts / "extra.css": "/* 追加自定义样式（基础样式已由拼装器自动内联） */\n",
        d / "deck_manifest.json": json.dumps({
            "title": args.title or "项目会动纪要",
            "output": args.output or "output_deck.html",
            "theme": "t1",
            "slide_files": ["parts/s01.html", "parts/s02.html"],
            "slide_extra_classes": {"1": "cover"},
            "css_files": ["parts/extra.css"],
            "echarts": True,
            "media": {},
            "js_files": ["parts/deck.js"]
        }, ensure_ascii=False, indent=2) + "\n",
    }
    created, skipped = [], []
    for p, content in files.items():
        if p.exists() and not args.force:
            skipped.append(str(p))
            continue
        p.write_text(content, encoding="utf-8", newline="\n")
        created.append(str(p))
    manifest = str(d / "deck_manifest.json")
    print(json.dumps({"ok": True, "manifest": manifest, "created": created, "skipped_existing": skipped,
                      "next": '编辑 parts/ 下片段后运行：python -X utf8 "%s" build "%s"' % (str(Path(__file__).resolve()), manifest)},
                     ensure_ascii=False, indent=2))


def main():
    ap = argparse.ArgumentParser(description="分页片段拼装会动 HTML（禁巨型三引号模板与正则改写）")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init", help="生成最小可跑分页工程骨架")
    p.add_argument("--dir", required=True)
    p.add_argument("--title", default="")
    p.add_argument("--output", default="", help="成品 HTML 相对工程目录的路径")
    p.add_argument("--force", action="store_true")
    p.set_defaults(func=cmd_init)

    b = sub.add_parser("build", help="按 manifest 拼装并校验成品 HTML")
    b.add_argument("manifest")
    b.add_argument("--check-only", action="store_true")
    def _run_build(a):
        info, code = build_from_manifest(a.manifest, check_only=a.check_only)
        print(json.dumps(info, ensure_ascii=False, indent=2))
        sys.exit(code)
    b.set_defaults(func=_run_build)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
