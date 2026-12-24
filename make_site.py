"""由國語英雄傳（已含學期選單、錯題本、雲端最高分）的頁面產生社會版。後台網址放在 backend_url.txt。"""
import re, os, shutil

SRC = '../國語英雄傳'
URL = 'https://cyysongyy.github.io/social-hero/'
GAS = open('backend_url.txt').read().strip() if os.path.exists('backend_url.txt') else ''
rd = lambda n: open(os.path.join(SRC, n), encoding='utf-8').read().replace('\r\n', '\n')
s = rd('index.html')

def sub(pattern, new, flags=re.S):
    global s
    s, n = re.subn(pattern, lambda m: new, s, flags=flags)
    assert n >= 1, pattern

sub(r"const BACKEND = '[^']*';", "const BACKEND = '%s';" % GAS)
sub(r"const GRADES = \[[^\]]*\];", "const GRADES = ['3上','3下','4上','4下','5上','5下','6上','6下'];")
sub(r"ch_", "sh_")
sub(r"國語英雄傳", "社會英雄傳")
sub(r"國小 1–6 全年級　國語生字語詞闖關", "國小 3–6 年級　南一版社會闖關")
sub(r"掃描 QR Code 進入社會英雄傳", "掃描 QR Code 進入社會英雄傳")
sub(r'\s*<div class="howto">.*?</div>\s*(?=<div class="teacher-bar">)', '\n    ')
sub(r'<div class="grp"><span class="glab">學生／家長</span><a class="pillbtn" href="student-guide\.html">[^<]*</a></div>', '')
sub(r'<a class="pillbtn" href="principal\.html">校長後台</a>', '<a class="pillbtn" href="principal.html" style="border-color:#e0e0e0;color:#bbb;padding:5px 14px;font-size:.9rem" title="校長後台">🔒</a>')
sub(r'<div class="teacher-bar">', '<div class="teacher-bar"><div class="grp"><a class="pillbtn" href="https://cyysongyy.github.io/CG-EXAM/">🏠 辰光英雄傳總入口</a></div>')
sub(r'<script src="zhuyin\.js"></script>\n', '')
sub(r"https://cyysongyy\.github\.io/chinese-hero/", URL)
sub(r'📖 ✏️ 📝', '🌏 🗺️ 🏛️')
# 年級下拉：只列三～六年級；一、二年級的班級不自動帶入
sub(r"CN\.forEach\(\(c, i\) => \$\('s-grade'\)\.append\(el\('option', \{ value: String\(i \+ 1\) \}, c \+ '年級'\)\)\);",
    "CN.forEach((c, i) => { if (i >= 2) $('s-grade').append(el('option', { value: String(i + 1) }, c + '年級')); });")
sub(r"if \(gi >= 0\) \{ \$\('s-grade'\)\.value", "if (gi >= 2) { $('s-grade').value")
# 是非題的兩個選項不打亂（○ 在前、✗ 在後）
sub(r"/都對\|都不對\|以上\|上述\|皆\|兩個/\.test\(o\.t\)", "/都對|都不對|以上|上述|皆|兩個|^○ 正確/.test(o.t)")
if not GAS:
    sub(r'成績會記錄給老師。', '試用版：成績只存在這台電腦。')
open('index.html', 'w', encoding='utf-8', newline='\n').write(s)
shutil.copy(os.path.join(SRC, 'roster.js'), 'roster.js')

for name in ['teacher.html', 'principal.html']:
    p = rd(name)
    p, n = re.subn(r"(const (?:BACKEND|GAS_URL)\s*=\s*)'[^']*'", lambda m: m.group(1) + "'" + GAS + "'", p)
    assert n == 1, name
    p = p.replace('國語英雄傳', '社會英雄傳').replace('chinese-hero', 'social-hero').replace('ch_', 'sh_').replace('國語', '社會')
    open(name, 'w', encoding='utf-8', newline='\n').write(p)
open('README.md', 'w', encoding='utf-8').write(
    '# 社會英雄傳（試用版）\n\n' + URL + '\n\n國小三至六年級社會領域練習。依南一版單元架構，每單元 10 題（6 題選擇＋4 題是非），共 100 分；'
    '題目由 AI 協助編寫，未使用課本原文。本網站與南一書局無關。\n\n改題目：編輯 `bank/*.txt`，執行 `python build.py`。\n')
open('.gitignore', 'w').write('backend/\n__pycache__/\n')
