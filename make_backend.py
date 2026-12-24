"""由數學版後台產生國語版 backend/Code.gs（含密碼，backend/ 不上傳 GitHub）。"""
import os, re, json, subprocess

P = r'E:\辰光\evaluation\數學英雄傳\backend\Code_secure.gs'
if not os.path.exists(P): P = '../數學英雄傳/backend/Code_secure.gs'
src = open(P, encoding='utf-8-sig').read().replace('\r\n', '\n')
roster = json.loads(subprocess.run(['node', '-e', "global.window={};require('./roster.js');process.stdout.write(JSON.stringify(window.ROSTER))"],
                                   capture_output=True, check=True).stdout.decode('utf-8'))
rows = [[c, int(seat), name] for c, lst in roster.items() for seat, name in lst]

s, n = re.subn(r"var SS_ID = '[^']*';", "var SS_ID = ''; // 綁定在試算表上的指令碼，用目前這份試算表", src)
assert n == 1
s = s.replace('數學英雄傳', '社會英雄傳').replace('https://cyysongyy.github.io/math-hero/', 'https://cyysongyy.github.io/social-hero/').replace('「數學英雄」', '「社會英雄」')
a = s.index('// 安裝（取代舊的程式）：'); b = s.index('// 密碼規則：')
s = s[:a] + """// 安裝：
// 1. 新試算表「社會英雄」→「擴充功能」→「Apps Script」，把這整個檔案貼進 Code.gs，儲存。
// 2. 上方函式選單選「初始設定」→「執行」→ 允許授權。
// 3. 右上「部署」→「新增部署作業」→ 類型「網頁應用程式」
//    → 執行身分「我」、誰可以存取「任何人」→「部署」→ 複製網址。
""" + s[b:]
s += """
// ================================================================
// 第一次安裝執行一次：建立成績分頁、學生名單、班級密碼（重複執行不會清掉資料）
// ================================================================
var INIT_ROSTER = """ + json.dumps(rows, ensure_ascii=False, separators=(',', ':')) + """;
function 初始設定() {
  sheet_(SH_LOG, LOG_HEAD);
  var sh = rosterSheet_();
  INIT_ROSTER.forEach(function (r) {
    if (!findRosterRow_(sh, r[0], String(r[1]))) sh.appendRow([r[0], r[1], r[2], 0, 0, 0, 0]);
  });
  建立班級密碼();
}
"""

# 科任老師後台密碼（只能看成績與錯題本）
s = s.replace("var PRINCIPAL_PW = '1204';", "var SUBJECT_PW = '1234'; // ← 科任老師後台密碼（可看全校成績，不能改公告與密碼）\nvar PRINCIPAL_PW = '1204';", 1)
a1 = "if (a === 'getAllLogs')      { if (!_checkPrincipalPw(body.pw))"
assert a1 in s
s = s.replace(a1, "if (a === 'verifySubject')   return json_({ ok: _checkViewPw(body.pw) });\n    if (a === 'getAllLogs')      { if (!_checkViewPw(body.pw))", 1)
s = s.replace("if (b.role === 'principal') {\n        if (!_checkPrincipalPw(b.pw))", "if (b.role === 'principal' || b.role === 'subject') {\n        if (!(b.role === 'subject' ? _checkViewPw(b.pw) : _checkPrincipalPw(b.pw)))", 1)
assert "b.role === 'subject' ?" in s
s += """
// 科任老師密碼（或校長／萬用密碼）可查看成績與錯題本
function _checkViewPw(pw) {
  pw = String(pw || '');
  var okSubject = locked_(function () {
    if (adminLocked_()) return false;
    return !!SUBJECT_PW && pw === String(SUBJECT_PW);
  });
  return okSubject || _checkPrincipalPw(pw);
}
"""
# 建立班級密碼 會把預設碼寫回 001，但不動老師自訂密碼
os.makedirs('backend', exist_ok=True)
open('backend/Code.gs', 'w', encoding='utf-8', newline='\n').write(s)
print('students', len(rows), 'classes', len(roster))
