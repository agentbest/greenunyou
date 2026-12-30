"""料金・任せる範囲・経験談の検査：python -X utf8 tools/check-plan.py [slug…]（省略で全部）。NGがあれば終了コード1"""
import re,sys,glob,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','media','_articles')
want=sys.argv[1:] or sorted(os.path.basename(f)[:-3] for f in glob.glob(D+'/*.md'))
TALK=r'当社がよく受ける|よく受ける(ご)?相談|相談で(最も|もっとも|一番)?多い|相談の中で|相談が多い|相談は多く|多く寄せられ|ご相談をいただく|受ける相談|思い込みに出会|感じること(が|は)多|お問い合わせで多い'
REPLY=r'応募対応|応募者対応|応募者への返信|返信対応|見送りの連絡'
ng=0
for s in want:
    t=open(f'{D}/{s}.md',encoding='utf8').read(); body=t.split('\n---',1)[1]; e=[]
    whole=t.replace('*','')
    if re.search(r'50\s?万円',whole):
        if not re.search(r'(月額|月)\s?10\s?万円',whole): e.append('50万円だけで月額10万円が無い')
        if not re.search(r'Greenの(ご)?利用料(金)?(は|も|が|とは|には|を|、)',whole): e.append('Greenの利用料金は別、が無い')
    if re.search(r'(面談|面接)(課金|1件\s?2万円)|月額10万円[〜～]|3プラン|3つのプラン',whole): e.append('終わったプラン')
    for p in re.split(r'\n\s*\n',body):
        q=p.replace('*','')
        if re.search(r'(初期費用|月額(の)?(固定)?(費|費用)?|固定費)[^。]{0,25}(かかりません|ありません|不要|0円|なし|無し|いただきません|発生しません)',q) and not re.search('完全成果報酬',q): e.append('月額なし（完全成果報酬の語が同じ段落に無い）「'+q[:30]+'」')
        for m in re.findall(r'[^。\n]*(?:当社|エージェントベスト|Green運用代行)[^。\n]*。?',q):
            if re.search(REPLY,m) and not re.search('月額',q): e.append('要確認：返信を当社の仕事にしていないか「'+m[:60]+'」')
        m=re.search(TALK,q)
        if m: e.append('数えていない経験談「'+m.group(0)+'」')
    if e: ng+=1; print(s,'／'.join(dict.fromkeys(e)))
print(f'{len(want)}本／NG {ng}'); sys.exit(1 if ng else 0)
