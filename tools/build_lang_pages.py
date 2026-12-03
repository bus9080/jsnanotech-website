#!/usr/bin/env python3
"""Build the Korean, Chinese and Japanese entry pages from index.html.

index.html is the English master and already holds all four languages.
Each copy (ko/index.html, zh/index.html, ja/index.html) opens in its own
language, with its own title, description and canonical URL, so Google,
Naver and Baidu can index each language separately.

Run after every edit to index.html:  python3 tools/build_lang_pages.py
(The GitHub Action in .github/workflows/lang-pages.yml also runs it on push.)
"""
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://www.jsnanotech.com"

PAGES = {
    "ko": dict(
        html_lang="ko", locale="ko_KR",
        title="JS Nanotechnologies | PET 배리어 마스터배치 · 양자점 진단 · 나노 센서",
        desc="JS Nanotechnologies는 PET 재활용을 고려해 설계된 단층 PET 병용 나노 첨가제 마스터배치, 양자점 식품 안전·진단 키트, 나노 센서를 개발합니다. 중국 후베이성 다예 공장 2027년 3월 가동 예정.",
        keywords="JS Nanotechnologies, JS 나노, PET 마스터배치, 탄산 유지 PET 병, 단층 PET 병, 나노 첨가제, 양자점, 진단 키트, 나노 센서",
    ),
    "zh": dict(
        html_lang="zh-Hans", locale="zh_CN",
        title="JS Nanotechnologies | PET 阻隔母粒 · 量子点检测 · 纳米传感器",
        desc="JS Nanotechnologies 开发用于单层 PET 瓶的纳米添加剂母粒（为 PET 回收而设计），以及量子点食品安全与诊断检测和纳米传感器。湖北大冶工厂计划于 2027 年 3 月投产。",
        keywords="JS Nanotechnologies, PET 阻隔母粒, PET 母粒, 碳酸饮料瓶, 单层 PET 瓶, 纳米添加剂, 量子点, 农药残留检测, 纳米传感器, 大冶",
    ),
    "ja": dict(
        html_lang="ja", locale="ja_JP",
        title="JS Nanotechnologies | PETバリアマスターバッチ・量子ドット検査・ナノセンサー",
        desc="JS Nanotechnologiesは、PETリサイクルを前提に設計した単層PETボトル用ナノ添加剤マスターバッチ、量子ドットによる食品安全・診断検査、ナノセンサーを開発しています。中国湖北省大冶工場は2027年3月稼働予定。",
        keywords="JS Nanotechnologies, PET マスターバッチ, 単層PETボトル, ナノ添加剤, 量子ドット, 診断, ナノセンサー",
    ),
}


def sub1(pattern, repl, s):
    out, n = re.subn(pattern, lambda m: repl, s, count=1)
    if n != 1:
        raise SystemExit(f"pattern not found: {pattern}")
    return out


def build(lang, cfg, master):
    s = master
    url = f"{SITE}/{lang}/"
    t, d = cfg["title"], cfg["desc"]
    s = sub1(r'<html lang="en" data-lang="en">',
             f'<html lang="{cfg["html_lang"]}" data-lang="{lang}" data-page-lang="{lang}">', s)
    s = sub1(r"<title>[^<]*</title>", f"<title>{t}</title>", s)
    s = sub1(r'<meta name="description" content="[^"]*">',
             f'<meta name="description" content="{d}">\n<meta name="keywords" content="{cfg["keywords"]}">', s)
    s = sub1(r'<meta property="og:locale" content="[^"]*">', f'<meta property="og:locale" content="{cfg["locale"]}">', s)
    s = sub1(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', s)
    s = sub1(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{t}">', s)
    s = sub1(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{d}">', s)
    s = sub1(r'<meta name="twitter:title" content="[^"]*">', f'<meta name="twitter:title" content="{t}">', s)
    s = sub1(r'<meta name="twitter:description" content="[^"]*">', f'<meta name="twitter:description" content="{d}">', s)
    s = sub1(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', s)
    # The copy lives one folder down, so make the site's relative asset paths root-absolute.
    s = re.sub(r'((?:src|href|poster)=")(img|video|news)/', r"\1/\2/", s)
    # The in-page title script resets document.title on load; keep the localized title on the home view.
    s = sub1(r'document\.title = h==="home" \? "[^"]*" :', f'document.title = h==="home" ? "{t}" :', s)
    banner = "<!-- Generated from index.html by tools/build_lang_pages.py. Do not edit; edit index.html and rebuild. -->\n"
    return s.replace("<!doctype html>\n", "<!doctype html>\n" + banner, 1)


def main():
    master = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    for lang, cfg in PAGES.items():
        os.makedirs(os.path.join(ROOT, lang), exist_ok=True)
        with open(os.path.join(ROOT, lang, "index.html"), "w", encoding="utf-8") as f:
            f.write(build(lang, cfg, master))
        print("built", lang)


if __name__ == "__main__":
    main()
