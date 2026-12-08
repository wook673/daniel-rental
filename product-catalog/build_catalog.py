# -*- coding: utf-8 -*-
"""catalog.json → 단일 HTML 카탈로그(catalog.html) 생성"""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
data = json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))

# 카테고리 재분류: (원래 루트 이름, 하위분류 이름) -> 옮길 루트 이름
RECATEGORIZE = {
    ("환경가전", "가습기"): "생활가전",
    ("환경가전", "공기청정기"): "생활가전",
    ("환경가전", "제습기"): "생활가전",
    ("환경가전", "비데"): "생활가전",
    ("환경가전", "연수기"): "생활가전",
}

def apply_recategorize(data):
    roots = {r["name"]: r for r in data}
    for (src_name, sub_name), dst_name in RECATEGORIZE.items():
        src, dst = roots.get(src_name), roots.get(dst_name)
        if not src or not dst:
            continue
        moving = [s for s in src["subcategories"] if s["name"] == sub_name]
        src["subcategories"] = [s for s in src["subcategories"] if s["name"] != sub_name]
        dst["subcategories"].extend(moving)
    # 하위분류가 모두 빠져 비게 된 루트는 제거
    data[:] = [r for r in data if r["subcategories"]]

apply_recategorize(data)

# ── 영업 추천멘트(ments.json) 매칭 ─────────────────────────────
def _norm_code(s):
    """모델코드 정규화: 대문자화 + 영숫자만"""
    return re.sub(r"[^A-Z0-9]", "", (s or "").upper())

def _find_ment(code, code2ment, codes_sorted):
    """정확 일치 우선, 없으면 접두 일치(색상/자가관리 접미 흡수, 길이차 3 이내)"""
    if code in code2ment:
        return code2ment[code]
    if len(code) < 6:
        return None
    for mc, ment in codes_sorted:
        shorter, longer = (mc, code) if len(mc) <= len(code) else (code, mc)
        if len(shorter) >= 6 and len(longer) - len(shorter) <= 3 and longer.startswith(shorter):
            return ment
    return None

def apply_ments(data):
    ments_file = HERE / "ments.json"
    if not ments_file.exists():
        return 0
    ments = json.loads(ments_file.read_text(encoding="utf-8"))
    code2ment = {}
    for m in ments:
        for c in m["models"]:
            code2ment.setdefault(c, m["ment"])
    codes_sorted = sorted(code2ment.items(), key=lambda kv: -len(kv[0]))
    matched = 0
    for r in data:
        for s in r["subcategories"]:
            for p in s["products"]:
                # "WD723RK/WD723RE"처럼 슬래시로 나뉜 경우 각각 비교
                for part in (p.get("model") or "").split("/"):
                    ment = _find_ment(_norm_code(part), code2ment, codes_sorted)
                    if ment:
                        p["ment"] = ment
                        matched += 1
                        break
    return matched

_ment_count = apply_ments(data)

# 파일 크기 절감: url은 goodscode로 JS에서 복원, 이미지 공통 접두 제거
IMG_PREFIX = "https://tlpcserver.imakeweb.co.kr/data/goods/"
for _r in data:
    for _s in _r["subcategories"]:
        for _p in _s["products"]:
            _p.pop("url", None)
            if (_p.get("image") or "").startswith(IMG_PREFIX):
                _p["image"] = _p["image"][len(IMG_PREFIX):]

TEMPLATE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>제품 카탈로그</title>
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<style id="ui-shadcn">
/*! tailwindcss v4.3.5 | MIT License | https://tailwindcss.com */
@layer properties{@supports (((-webkit-hyphens:none)) and (not (margin-trim:block))) or ((-moz-orient:inline) and (not (color:rgb(from red r g b)))){*,:before,:after,::backdrop{--tw-leading:initial;--tw-border-style:solid;--tw-font-weight:initial;--tw-tracking:initial;--tw-ordinal:initial;--tw-slashed-zero:initial;--tw-numeric-figure:initial;--tw-numeric-spacing:initial;--tw-numeric-fraction:initial;--tw-shadow:0 0 #0000;--tw-shadow-color:initial;--tw-shadow-alpha:100%;--tw-inset-shadow:0 0 #0000;--tw-inset-shadow-color:initial;--tw-inset-shadow-alpha:100%;--tw-ring-color:initial;--tw-ring-shadow:0 0 #0000;--tw-inset-ring-color:initial;--tw-inset-ring-shadow:0 0 #0000;--tw-ring-inset:initial;--tw-ring-offset-width:0px;--tw-ring-offset-color:#fff;--tw-ring-offset-shadow:0 0 #0000}}}@layer theme{:root,:host{--spacing:.25rem;--text-xs:.75rem;--text-xs--line-height:calc(1 / .75);--text-sm:.875rem;--text-sm--line-height:calc(1.25 / .875);--text-base:1rem;--text-base--line-height:calc(1.5 / 1);--text-lg:1.125rem;--text-lg--line-height:calc(1.75 / 1.125);--font-weight-normal:400;--font-weight-medium:500;--font-weight-semibold:600;--tracking-tight:-.025em;--leading-snug:1.375;--leading-normal:1.5;--animate-pulse:pulse 2s cubic-bezier(.4, 0, .6, 1) infinite;--default-transition-duration:.15s;--default-transition-timing-function:cubic-bezier(.4, 0, .2, 1)}}@layer utilities;:root{--background:#fff;--foreground:#182420;--card:#fff;--card-foreground:#182420;--primary:#12513a;--primary-foreground:#fafaf9;--secondary:#f1f5f2;--muted:#f4f6f5;--muted-foreground:#64726b;--accent:#e9f1ec;--accent-foreground:#12513a;--destructive:#d03030;--border:#e2e8e3;--input:#d5ddd7;--ring:#0d6b4a;--radius:.625rem;--bg:var(--background);--surface:var(--card);--ink:var(--foreground);--faint:#8b9892;--line:var(--border);--line-strong:var(--input);--point:var(--primary);--point-soft:var(--accent);--price:var(--primary);--mono:ui-monospace, "SF Mono", SFMono-Regular, Menlo, Consolas, "Cascadia Mono", monospace}*{box-sizing:border-box;border-color:var(--border);margin:0;padding:0}html{-webkit-text-size-adjust:100%}body{background-color:var(--muted)}@supports (color:color-mix(in lab, red, red)){body{background-color:color-mix(in oklab, var(--muted) 40%, transparent)}}body{font-family:Pretendard Variable,Pretendard,-apple-system,BlinkMacSystemFont,Apple SD Gothic Neo,Malgun Gothic,sans-serif;font-size:var(--text-sm);line-height:var(--tw-leading,var(--text-sm--line-height));--tw-leading:var(--leading-normal);line-height:var(--leading-normal);color:var(--foreground);-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;overflow-x:hidden}a{color:inherit;text-decoration:none}header{z-index:20;border-bottom-style:var(--tw-border-style);background-color:var(--background);border-bottom-width:1px;position:sticky;top:0}.header-inner{align-items:center;column-gap:calc(var(--spacing) * 5);row-gap:calc(var(--spacing) * 3);padding-inline:calc(var(--spacing) * 5);padding-block:calc(var(--spacing) * 3.5);flex-wrap:wrap;max-width:1440px;margin-inline:auto;display:flex}.brand{align-items:baseline;gap:calc(var(--spacing) * 2.5);flex-shrink:0;display:flex}.brand h1{font-size:var(--text-lg);line-height:var(--tw-leading,var(--text-lg--line-height));--tw-font-weight:var(--font-weight-semibold);font-weight:var(--font-weight-semibold);--tw-tracking:var(--tracking-tight);letter-spacing:var(--tracking-tight)}.brand small{font-size:var(--text-xs);line-height:var(--tw-leading,var(--text-xs--line-height));--tw-font-weight:var(--font-weight-normal);font-weight:var(--font-weight-normal);color:var(--muted-foreground);--tw-numeric-spacing:tabular-nums;font-variant-numeric:var(--tw-ordinal, ) var(--tw-slashed-zero, ) var(--tw-numeric-figure, ) var(--tw-numeric-spacing, ) var(--tw-numeric-fraction, )}.controls{justify-content:flex-end;align-items:center;gap:calc(var(--spacing) * 2.5);flex-wrap:wrap;flex:1;display:flex}.field{align-items:center;display:flex;position:relative}.controls select,.controls input{height:calc(var(--spacing) * 9);border-radius:calc(var(--radius) - 2px);border-style:var(--tw-border-style);border-width:1px;border-color:var(--input);background-color:var(--background);width:100%;min-width:0;padding-inline:calc(var(--spacing) * 3);padding-block:var(--spacing);font-size:var(--text-sm);line-height:var(--tw-leading,var(--text-sm--line-height));--tw-shadow:0 1px 2px 0 var(--tw-shadow-color,#0000000d);box-shadow:var(--tw-inset-shadow), var(--tw-inset-ring-shadow), var(--tw-ring-offset-shadow), var(--tw-ring-shadow), var(--tw-shadow);transition-property:color,box-shadow;transition-timing-function:var(--tw-ease,var(--default-transition-timing-function));transition-duration:var(--tw-duration,var(--default-transition-duration));--tw-outline-style:none;outline-style:none}:is(.controls select,.controls input)::placeholder{color:var(--muted-foreground)}:is(.controls select,.controls input):focus-visible{border-color:var(--ring);--tw-ring-shadow:var(--tw-ring-inset, ) 0 0 0 calc(3px + var(--tw-ring-offset-width)) var(--tw-ring-color,currentcolor);box-shadow:var(--tw-inset-shadow), var(--tw-inset-ring-shadow), var(--tw-ring-offset-shadow), var(--tw-ring-shadow), var(--tw-shadow);--tw-ring-color:var(--ring)}@supports (color:color-mix(in lab, red, red)){:is(.controls select,.controls input):focus-visible{--tw-ring-color:color-mix(in oklab, var(--ring) 50%, transparent)}}.controls select,.controls input{font-family:inherit}.controls select{cursor:pointer;padding-right:calc(var(--spacing) * 9);appearance:none;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='16' height='16' viewBox='0 0 24 24' fill='none' stroke='%2364726b' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><polyline points='6 9 12 15 18 9'/></svg>");background-position:right 12px center;background-repeat:no-repeat}.search{flex:1;min-width:220px;max-width:420px}.search input{padding-left:38px}.search svg{pointer-events:none;left:calc(var(--spacing) * 3);width:calc(var(--spacing) * 4);height:calc(var(--spacing) * 4);color:var(--muted-foreground);position:absolute}#count{font-size:var(--text-sm);line-height:var(--tw-leading,var(--text-sm--line-height));--tw-font-weight:var(--font-weight-medium);font-weight:var(--font-weight-medium);white-space:nowrap;color:var(--primary);--tw-numeric-spacing:tabular-nums;font-variant-numeric:var(--tw-ordinal, ) var(--tw-slashed-zero, ) var(--tw-numeric-figure, ) var(--tw-numeric-spacing, ) var(--tw-numeric-fraction, );flex-shrink:0}main{padding-inline:calc(var(--spacing) * 5);padding-top:calc(var(--spacing) * 5);padding-bottom:calc(var(--spacing) * 10);max-width:1440px;margin-inline:auto}.cat-group{margin-top:36px}.cat-group:first-child{margin-top:8px}.cat-head{margin-bottom:calc(var(--spacing) * 4);align-items:baseline;gap:calc(var(--spacing) * 2.5);padding-inline:calc(var(--spacing) * .5);display:flex}.cat-head .root{font-size:var(--text-base);line-height:var(--tw-leading,var(--text-base--line-height));--tw-font-weight:var(--font-weight-semibold);font-weight:var(--font-weight-semibold);--tw-tracking:var(--tracking-tight);letter-spacing:var(--tracking-tight)}.cat-head .chev{font-size:var(--text-sm);line-height:var(--tw-leading,var(--text-sm--line-height));color:var(--muted-foreground)}.cat-head .sub{font-size:var(--text-sm);line-height:var(--tw-leading,var(--text-sm--line-height));--tw-font-weight:var(--font-weight-medium);font-weight:var(--font-weight-medium);color:var(--primary);align-self:center}.cat-head .rule{background-color:var(--border);flex:1;align-self:center;height:1px}.cat-head .cnt{font-size:var(--text-xs);line-height:var(--tw-leading,var(--text-xs--line-height));color:var(--muted-foreground);--tw-numeric-spacing:tabular-nums;font-variant-numeric:var(--tw-ordinal, ) var(--tw-slashed-zero, ) var(--tw-numeric-figure, ) var(--tw-numeric-spacing, ) var(--tw-numeric-fraction, );flex-shrink:0}.grid{grid-template-columns:repeat(auto-fill,minmax(196px,1fr));gap:16px;display:grid}@keyframes card-in{0%{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}.card{border-radius:calc(var(--radius) + 4px);border-style:var(--tw-border-style);background-color:var(--card);color:var(--card-foreground);--tw-shadow:0 1px 3px 0 var(--tw-shadow-color,#0000001a), 0 1px 2px -1px var(--tw-shadow-color,#0000001a);box-shadow:var(--tw-inset-shadow), var(--tw-inset-ring-shadow), var(--tw-ring-offset-shadow), var(--tw-ring-shadow), var(--tw-shadow);transition-property:box-shadow;transition-timing-function:var(--tw-ease,var(--default-transition-timing-function));transition-duration:var(--tw-duration,var(--default-transition-duration));animation:.35s ease-out both card-in;animation-delay:calc(var(--i,0) * 20ms);border-width:1px;flex-direction:column;display:flex;position:relative;overflow:hidden}.card a.plink{flex-direction:column;flex:1;display:flex}.card a:focus-visible{--tw-ring-shadow:var(--tw-ring-inset, ) 0 0 0 calc(3px + var(--tw-ring-offset-width)) var(--tw-ring-color,currentcolor);box-shadow:var(--tw-inset-shadow), var(--tw-inset-ring-shadow), var(--tw-ring-offset-shadow), var(--tw-ring-shadow), var(--tw-shadow);--tw-ring-color:var(--ring)}@supports (color:color-mix(in lab, red, red)){.card a:focus-visible{--tw-ring-color:color-mix(in oklab, var(--ring) 50%, transparent)}}.card a:focus-visible{--tw-outline-style:none;border-radius:12px;outline-style:none}.feebtn{height:calc(var(--spacing) * 9);border-top-style:var(--tw-border-style);padding-inline:calc(var(--spacing) * 4);font-size:var(--text-xs);line-height:var(--tw-leading,var(--text-xs--line-height));--tw-font-weight:var(--font-weight-medium);font-weight:var(--font-weight-medium);color:var(--primary);transition-property:color,background-color,border-color,outline-color,text-decoration-color,fill,stroke,--tw-gradient-from,--tw-gradient-via,--tw-gradient-to;transition-timing-function:var(--tw-ease,var(--default-transition-timing-function));transition-duration:var(--tw-duration,var(--default-transition-duration));border-top-width:1px;justify-content:center;align-items:center;display:flex}@media (hover:hover){.feebtn:hover{background-color:var(--accent);color:var(--accent-foreground)}.card:hover{--tw-shadow:0 4px 6px -1px var(--tw-shadow-color,#0000001a), 0 2px 4px -2px var(--tw-shadow-color,#0000001a);box-shadow:var(--tw-inset-shadow), var(--tw-inset-ring-shadow), var(--tw-ring-offset-shadow), var(--tw-ring-shadow), var(--tw-shadow)}}.thumb{aspect-ratio:1;border-bottom-style:var(--tw-border-style);background-color:var(--background);padding:calc(var(--spacing) * 4);border-bottom-width:1px;justify-content:center;align-items:center;display:flex;overflow:hidden}.thumb.sk{animation:var(--animate-pulse);background-color:var(--accent)}.thumb.sk:has(img.ld){background:var(--background);animation:none}.thumb img{object-fit:contain;mix-blend-mode:multiply;opacity:0;max-width:100%;max-height:100%;transition:opacity .3s}.thumb img.ld{opacity:1}.thumb .noimg{font-size:var(--text-xs);line-height:var(--tw-leading,var(--text-xs--line-height));color:var(--muted-foreground)}.info{gap:calc(var(--spacing) * 1.5);padding-inline:calc(var(--spacing) * 3.5);padding-top:calc(var(--spacing) * 3);padding-bottom:calc(var(--spacing) * 3.5);flex-direction:column;flex:1;display:flex}.model{--tw-font-weight:var(--font-weight-medium);font-size:11px;font-weight:var(--font-weight-medium);word-break:break-all;color:var(--muted-foreground)}.pname{font-size:var(--text-sm);line-height:var(--tw-leading,var(--text-sm--line-height));--tw-leading:var(--leading-snug);line-height:var(--leading-snug);--tw-font-weight:var(--font-weight-medium);font-weight:var(--font-weight-medium);-webkit-line-clamp:2;-webkit-box-orient:vertical;flex:1;display:-webkit-box;overflow:hidden}.ment{margin-top:calc(var(--spacing) * .5);align-items:flex-start;gap:calc(var(--spacing) * 1.5);border-radius:calc(var(--radius) - 2px);background-color:var(--muted);padding-inline:calc(var(--spacing) * 2.5);padding-block:calc(var(--spacing) * 1.5);font-size:var(--text-xs);line-height:var(--tw-leading,var(--text-xs--line-height));--tw-leading:var(--leading-snug);line-height:var(--leading-snug);color:var(--foreground);display:flex}@supports (color:color-mix(in lab, red, red)){.ment{color:color-mix(in oklab, var(--foreground) 80%, transparent)}}.ment svg{margin-top:calc(var(--spacing) * .5);width:calc(var(--spacing) * 3);height:calc(var(--spacing) * 3);color:var(--primary);flex-shrink:0}.ment .txt{-webkit-line-clamp:3;white-space:pre-line;-webkit-box-orient:vertical;display:-webkit-box;overflow:hidden}.prices{margin-top:calc(var(--spacing) * 2);border-top-style:var(--tw-border-style);padding-top:calc(var(--spacing) * 2.5);border-top-width:1px}.p1{align-items:baseline;gap:var(--spacing);font-size:var(--text-lg);line-height:var(--tw-leading,var(--text-lg--line-height));--tw-font-weight:var(--font-weight-semibold);font-weight:var(--font-weight-semibold);--tw-tracking:var(--tracking-tight);letter-spacing:var(--tracking-tight);color:var(--primary);--tw-numeric-spacing:tabular-nums;font-variant-numeric:var(--tw-ordinal, ) var(--tw-slashed-zero, ) var(--tw-numeric-figure, ) var(--tw-numeric-spacing, ) var(--tw-numeric-fraction, );display:flex}.p1 .lab{font-size:var(--text-xs);line-height:var(--tw-leading,var(--text-xs--line-height));--tw-font-weight:var(--font-weight-medium);font-weight:var(--font-weight-medium);color:var(--muted-foreground)}.p2{margin-top:calc(var(--spacing) * 1.5);align-items:center;gap:calc(var(--spacing) * 1.5);font-size:var(--text-xs);line-height:var(--tw-leading,var(--text-xs--line-height));--tw-font-weight:var(--font-weight-medium);font-weight:var(--font-weight-medium);color:var(--primary);--tw-numeric-spacing:tabular-nums;font-variant-numeric:var(--tw-ordinal, ) var(--tw-slashed-zero, ) var(--tw-numeric-figure, ) var(--tw-numeric-spacing, ) var(--tw-numeric-fraction, );display:inline-flex}.p2 .lab{--tw-font-weight:var(--font-weight-semibold);font-weight:var(--font-weight-semibold);opacity:.85}.more-wrap{justify-content:center;margin:32px 0 8px;display:flex}.more{height:calc(var(--spacing) * 10);cursor:pointer;justify-content:center;align-items:center;gap:calc(var(--spacing) * 2);border-radius:calc(var(--radius) - 2px);border-style:var(--tw-border-style);background-color:var(--background);padding-inline:calc(var(--spacing) * 6);font-size:var(--text-sm);line-height:var(--tw-leading,var(--text-sm--line-height));--tw-font-weight:var(--font-weight-medium);font-weight:var(--font-weight-medium);white-space:nowrap;--tw-shadow:0 1px 2px 0 var(--tw-shadow-color,#0000000d);box-shadow:var(--tw-inset-shadow), var(--tw-inset-ring-shadow), var(--tw-ring-offset-shadow), var(--tw-ring-shadow), var(--tw-shadow);transition-property:all;transition-timing-function:var(--tw-ease,var(--default-transition-timing-function));transition-duration:var(--tw-duration,var(--default-transition-duration));--tw-outline-style:none;border-width:1px;outline-style:none;flex-shrink:0;display:inline-flex}@media (hover:hover){.more:hover{background-color:var(--accent);color:var(--accent-foreground)}}.more:focus-visible{border-color:var(--ring);--tw-ring-shadow:var(--tw-ring-inset, ) 0 0 0 calc(3px + var(--tw-ring-offset-width)) var(--tw-ring-color,currentcolor);box-shadow:var(--tw-inset-shadow), var(--tw-inset-ring-shadow), var(--tw-ring-offset-shadow), var(--tw-ring-shadow), var(--tw-shadow);--tw-ring-color:var(--ring)}@supports (color:color-mix(in lab, red, red)){.more:focus-visible{--tw-ring-color:color-mix(in oklab, var(--ring) 50%, transparent)}}.more{font-family:inherit}.empty{padding-inline:calc(var(--spacing) * 5);padding-block:calc(var(--spacing) * 20);text-align:center;color:var(--muted-foreground)}.empty svg{margin-inline:auto;margin-bottom:calc(var(--spacing) * 4);width:calc(var(--spacing) * 12);height:calc(var(--spacing) * 12);color:var(--input)}.empty .t{margin-bottom:calc(var(--spacing) * 1.5);font-size:var(--text-base);line-height:var(--tw-leading,var(--text-base--line-height));--tw-font-weight:var(--font-weight-semibold);font-weight:var(--font-weight-semibold);color:var(--foreground)}.empty .d{font-size:var(--text-sm);line-height:var(--tw-leading,var(--text-sm--line-height));color:var(--muted-foreground)}footer{align-items:center;gap:calc(var(--spacing) * 3);padding-inline:calc(var(--spacing) * 5);padding-top:calc(var(--spacing) * 7);padding-bottom:calc(var(--spacing) * 11);font-size:var(--text-xs);line-height:var(--tw-leading,var(--text-xs--line-height));color:var(--muted-foreground);max-width:1440px;margin-inline:auto;display:flex}footer:before,footer:after{content:"";background:var(--border);flex:1;height:1px}footer .src,footer .date{white-space:nowrap}footer a{--tw-font-weight:var(--font-weight-medium);font-weight:var(--font-weight-medium)}@media (prefers-reduced-motion:reduce){.card,.thumb.sk{animation:none}}@media (max-width:768px){main{padding:18px 16px 36px}.grid{grid-template-columns:repeat(3,1fr);gap:14px}}@media (max-width:640px){.header-inner{gap:8px;padding:10px 12px 12px}.brand{justify-content:space-between;width:100%}.brand h1{font-size:17px}.controls{gap:8px;width:100%;min-width:0}.controls select,.controls input{height:44px;padding-left:12px;padding-right:12px;font-size:16px}.controls select{text-overflow:ellipsis;white-space:nowrap;background-position:right 10px center;padding-right:30px;overflow:hidden}.search{flex:auto;order:1;min-width:0;max-width:none}.search input{padding-left:38px}.search svg{left:12px}#count{order:2;align-items:center;height:44px;padding:0 12px;font-size:13px;display:inline-flex}.f-root,.f-sub{flex:calc(50% - 4px);order:3;min-width:0}}@media (max-width:480px){main{padding:14px 14px 30px}.grid{grid-template-columns:repeat(2,1fr);gap:10px}.card{border-radius:12px}.thumb{padding:10px}.info{gap:4px;padding:10px 11px 12px}.model{font-size:10px}.pname{font-size:13px}.ment{padding:5px 8px;font-size:11px}.prices{margin-top:6px;padding-top:8px}.p1{font-size:15.5px}.p2{font-size:11px}.cat-group{margin-top:26px}.cat-head{flex-wrap:nowrap;gap:8px;margin-bottom:12px}.cat-head .rule,.cat-head .cnt{display:none}.cat-head .root{white-space:nowrap;text-overflow:ellipsis;font-size:15px;overflow:hidden}.cat-head .chev{flex-shrink:0}.cat-head .sub{white-space:nowrap;flex-shrink:0;font-size:12px}.more-wrap{margin:24px 2px 4px}.more{width:100%}.empty{padding:60px 16px}footer{padding:22px 16px 34px}}@property --tw-leading{syntax:"*";inherits:false}@property --tw-border-style{syntax:"*";inherits:false;initial-value:solid}@property --tw-font-weight{syntax:"*";inherits:false}@property --tw-tracking{syntax:"*";inherits:false}@property --tw-ordinal{syntax:"*";inherits:false}@property --tw-slashed-zero{syntax:"*";inherits:false}@property --tw-numeric-figure{syntax:"*";inherits:false}@property --tw-numeric-spacing{syntax:"*";inherits:false}@property --tw-numeric-fraction{syntax:"*";inherits:false}@property --tw-shadow{syntax:"*";inherits:false;initial-value:0 0 #0000}@property --tw-shadow-color{syntax:"*";inherits:false}@property --tw-shadow-alpha{syntax:"<percentage>";inherits:false;initial-value:100%}@property --tw-inset-shadow{syntax:"*";inherits:false;initial-value:0 0 #0000}@property --tw-inset-shadow-color{syntax:"*";inherits:false}@property --tw-inset-shadow-alpha{syntax:"<percentage>";inherits:false;initial-value:100%}@property --tw-ring-color{syntax:"*";inherits:false}@property --tw-ring-shadow{syntax:"*";inherits:false;initial-value:0 0 #0000}@property --tw-inset-ring-color{syntax:"*";inherits:false}@property --tw-inset-ring-shadow{syntax:"*";inherits:false;initial-value:0 0 #0000}@property --tw-ring-inset{syntax:"*";inherits:false}@property --tw-ring-offset-width{syntax:"<length>";inherits:false;initial-value:0}@property --tw-ring-offset-color{syntax:"*";inherits:false;initial-value:#fff}@property --tw-ring-offset-shadow{syntax:"*";inherits:false;initial-value:0 0 #0000}@keyframes pulse{50%{opacity:.5}}
</style>
</head>
<body>
<header>
  <div class="header-inner">
    <div class="brand">
      <h1>제품 카탈로그</h1>
      <small id="meta"></small>
    </div>
    <div class="controls">
      <div class="field f-root"><select id="rootSel"><option value="">전체 카테고리</option></select></div>
      <div class="field f-sub"><select id="subSel"><option value="">전체 하위분류</option></select></div>
      <div class="field search">
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
        <input id="q" type="search" placeholder="검색 (예: 코웨이 비데, 삼성 정수기, WD723)">
      </div>
      <span id="count"></span>
    </div>
  </div>
</header>
<main id="main"></main>
<footer><span class="src">출처: <a href="https://tlpcserver.imakeweb.co.kr" target="_blank" rel="noopener">tlpcserver.imakeweb.co.kr</a></span><span class="date">수집일 __DATE__</span></footer>
<script>
const DATA = __DATA__;
const PAGE = 120;
let shown = PAGE;

const rootSel = document.getElementById('rootSel');
const subSel = document.getElementById('subSel');
const q = document.getElementById('q');
const main = document.getElementById('main');

let totalProducts = 0;
DATA.forEach(r => {
  const opt = document.createElement('option');
  opt.value = r.root; opt.textContent = r.name;
  rootSel.appendChild(opt);
  r.subcategories.forEach(s => totalProducts += s.products.length);
});
document.getElementById('meta').textContent = `총 ${totalProducts.toLocaleString()}개 · 중복 포함`;

function refreshSubs() {
  subSel.innerHTML = '<option value="">전체 하위분류</option>';
  const r = DATA.find(x => x.root === rootSel.value);
  if (r) r.subcategories.forEach(s => {
    const opt = document.createElement('option');
    opt.value = s.category || s.name; opt.textContent = `${s.name} (${s.products.length})`;
    subSel.appendChild(opt);
  });
}

function norm(s) { return (s||'').toLowerCase().replace(/\\s+/g,''); }
function esc(s) { return (s||'').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }

// 브랜드 표기 별칭: 어느 쪽으로 검색해도 매칭
const ALIAS = {
  'lg':['엘지'], '엘지':['lg'],
  'samsung':['삼성'], '삼성':['samsung'],
  'coway':['코웨이'], '코웨이':['coway'],
  '쿠쿠':['ckoo','cuckoo'], 'ckoo':['쿠쿠'], 'cuckoo':['쿠쿠','ckoo'],
};

function collect() {
  // 공백 기준 토큰 AND 검색: "코웨이 비데" → 코웨이 AND 비데 (이름·모델·카테고리명 대상)
  const kws = (q.value||'').toLowerCase().split(/\\s+/).filter(Boolean).map(norm);
  const out = [];
  for (const r of DATA) {
    if (rootSel.value && r.root !== rootSel.value) continue;
    for (const s of r.subcategories) {
      if (subSel.value && (s.category || s.name) !== subSel.value) continue;
      for (const p of s.products) {
        if (kws.length) {
          const hay = norm(p.name) + '\\u0000' + norm(p.model) + '\\u0000' + norm(r.name) + '\\u0000' + norm(s.name);
          if (!kws.every(k => hay.includes(k) || (ALIAS[k] || []).some(a => hay.includes(a)))) continue;
        }
        out.push({...p, _root:r.name, _sub:s.name});
      }
    }
  }
  return out;
}

const MENT_ICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>';

const IMG_BASE = 'https://tlpcserver.imakeweb.co.kr/data/goods/';
const VIEW_BASE = 'https://tlpcserver.imakeweb.co.kr/kor/mall/view.asp?goodscode=';
const SHOW_FEE = __FEE__; // false = 고객용(수수료 링크 숨김)

function card(p, ci) {
  const img = p.image
    ? `<img loading="lazy" src="${esc(p.image.startsWith('http') ? p.image : IMG_BASE + p.image)}" alt="" onload="this.classList.add('ld')" onerror="this.classList.add('ld')">`
    : '<span class="noimg">이미지 준비중</span>';
  const p2 = p.price_card
    ? `<div class="p2"><span class="lab">카드할인</span>${esc(p.price_card)}</div>` : '';
  const ment = p.ment
    ? `<div class="ment">${MENT_ICON}<span class="txt">${esc(p.ment)}</span></div>` : '';
  const stagger = ci < 20 ? ci : 0; // 그리드당 앞 20개만 스태거, 이후 즉시
  const feeBtn = SHOW_FEE && p.model
    ? `<a class="feebtn" href="../index.html?q=${encodeURIComponent(p.model.split('/')[0])}" target="_blank" rel="noopener"><span>수수료 확인</span></a>` : '';
  return `<div class="card${p.ment ? ' has-ment' : ''}" style="--i:${stagger}"><a class="plink" href="${VIEW_BASE}${esc(p.goodscode)}" target="_blank" rel="noopener">
    <div class="thumb${p.image ? ' sk' : ''}">${img}</div>
    <div class="info">
      <div class="model">${esc(p.model)||'&nbsp;'}</div>
      <div class="pname">${esc(p.name)}</div>
      ${ment}
      <div class="prices">
        <div class="p1"><span class="lab">월</span>${esc(p.price_monthly)||'-'}</div>
        ${p2}
      </div>
    </div></a>${feeBtn}</div>`;
}

function render(reset) {
  if (reset) shown = PAGE;
  const items = collect();
  document.getElementById('count').textContent = `${items.length.toLocaleString()}개`;
  const slice = items.slice(0, shown);
  // 그룹별 전체 개수 (필터 결과 기준)
  const gcounts = {};
  for (const it of items) {
    const k = it._root + '>' + it._sub;
    gcounts[k] = (gcounts[k] || 0) + 1;
  }
  // 카테고리별 그룹 헤더
  let html = '', lastKey = '', gi = 0, ci = 0;
  for (const p of slice) {
    const key = p._root + '>' + p._sub;
    if (key !== lastKey) {
      if (lastKey) html += '</div></section>';
      gi++; ci = 0;
      html += `<section class="cat-group"><div class="cat-head">`
        + `<span class="root">${esc(p._root)}</span>`
        + `<span class="chev">›</span>`
        + `<span class="sub">${esc(p._sub)}</span>`
        + `<span class="rule"></span>`
        + `<span class="cnt">${gcounts[key].toLocaleString()}개</span></div><div class="grid">`;
      lastKey = key;
    }
    html += card(p, ci++);
  }
  if (lastKey) html += '</div></section>';
  if (items.length > shown)
    html += `<div class="more-wrap"><button class="more" onclick="shown+=${PAGE};render(false)">더 보기 <span style="opacity:.7">(${(items.length-shown).toLocaleString()}개 남음)</span></button></div>`;
  if (!items.length) html = `<div class="empty">
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
    <div class="t">검색 결과가 없습니다</div>
    <div class="d">다른 검색어나 카테고리를 선택해 보세요</div>
  </div>`;
  main.innerHTML = html;
}

rootSel.onchange = () => { refreshSubs(); render(true); };
subSel.onchange = () => render(true);
let t; q.oninput = () => { clearTimeout(t); t = setTimeout(() => render(true), 200); };
// ?q= 딥링크(챗봇 '카탈로그에서 보기'): 검색창에 넣고 기존 검색으로 렌더
{ const qp = new URLSearchParams(location.search).get('q'); if (qp) q.value = qp; }
render(true);
</script>
</body>
</html>
"""

import datetime
html = TEMPLATE.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
html = html.replace("__DATE__", datetime.date.today().isoformat())
# catalog.html = 내부용(수수료 링크 O), catalog_customer.html = 고객용(수수료 링크 X)
for fname, fee in (("catalog.html", "true"), ("catalog_customer.html", "false")):
    out = HERE / fname
    out.write_text(html.replace("__FEE__", fee), encoding="utf-8")
    print(f"OK {out} ({out.stat().st_size/1024/1024:.1f} MB)")
print(f"추천멘트 매칭 제품 {_ment_count}개")
