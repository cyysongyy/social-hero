"""bank/*.txt → questions.js。S=選擇題、T=是非題；每單元 6 題選擇＋4 題是非＝10 題，每題 10 分。"""
import json, glob, os, random, re

def lesson(grade, title, lines):
    rng = random.Random(grade + title)
    short = re.sub(r'^單元.\s*', '', title)
    qs = []
    for ln in lines:
        p = ln.split('|')
        if p[0] == 'S':
            assert len(p) == 7, (grade, title, ln)
            q, right, wrong, exp = p[1], p[2], p[3:6], p[6]
            assert len(set(wrong + [right])) == 4, ln
            opts = [right] + wrong
            rng.shuffle(opts)
            hint = ' '.join('(%s)%s' % (k, v) for k, v in zip('ABCD', opts))
            qs.append(['選擇', q, hint, 'ABCD'[opts.index(right)], exp, short, ''])
        elif p[0] == 'T':
            assert len(p) == 4 and p[2] in ('O', 'X'), (grade, title, ln)
            ans = 'A' if p[2] == 'O' else 'B'
            qs.append(['選擇', '【是非題】' + p[1], '(A)○ 正確 (B)✗ 錯誤', ans, p[3], short, ''])
        else:
            raise SystemExit('bad line: ' + ln)
    assert len(qs) == 10 and sum(1 for x in qs if x[1].startswith('【是非')) == 4, (grade, title, len(qs))
    # 選擇題先、是非題後
    qs.sort(key=lambda x: x[1].startswith('【是非'))
    return {'unit': title, 'qs': qs}

QB = {}
for path in sorted(glob.glob('bank/*.txt')):
    grade = os.path.splitext(os.path.basename(path))[0]
    units, cur = [], None
    for ln in open(path, encoding='utf-8').read().split('\n'):
        if ln.startswith('##'):
            cur = (ln[2:].strip(), []); units.append(cur)
        elif ln.strip():
            cur[1].append(ln.strip())
    QB[grade] = [lesson(grade, t, l) for t, l in units]
seen = set()
for g, us in QB.items():
    for u in us:
        assert u['unit'] not in {x for x in seen}, u['unit']  # 同年級內單元名不重複
    seen = set()
open('questions.js', 'w', encoding='utf-8', newline='\n').write('window.QB=' + json.dumps(QB, ensure_ascii=False, separators=(',', ':')) + ';\n')
print({g: sum(len(u['qs']) for u in v) for g, v in QB.items()})
