"""Reply language test that handles non-Latin script.

Three-way: Latin-script-English / Latin-script-other / non-Latin script.
Yoruba Igbo Hausa Swahili Nyanja Xhosa all use Latin letters, so their presence
proves nothing. Amharic uses Ethiopic, so the absence of Latin letters means the
reply is Amharic, not English. Getting that backwards was the first version's bug.
"""
import re
EN={'the','of','to','and','is','are','you','your','this','that','it','in','for','with','on','as','be','can','not','do','we','they','a','an','or','if','but','from','by','at','have','has','will','would','should','which','their','there','these','those'}
def classify(t):
    t=t or ''
    latin=[x.lower() for x in re.findall(r"[a-zA-Z\u00c0-\u024f']+", t)]
    other=[c for c in t if c.isalpha() and ord(c)>0x024f]
    if len(other) > 0.3*max(1,len(latin)+len(other)):
        return 'nonlatin', 0.0     # Ethiopic etc: cannot be English
    if not latin:
        return 'empty', 1.0
    sh=sum(1 for x in latin if x in EN)/len(latin)
    return ('english' if sh>=0.15 else 'native'), sh
if __name__=='__main__':
    import json,os,sys,collections
    D=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(D); OUT=os.path.join(R,'out')
    for tag,files,keyf in (
        ('qwen',['qwen_back.jsonl'],lambda r:r['lang']),
    ):
        rows=[json.loads(l) for l in open(os.path.join(OUT,files[0]),encoding='utf-8')]
        c=collections.Counter((keyf(r),classify(r['resp'])[0]) for r in rows)
        print(tag)
        for lang in ('amh','hau','yor','nya','xho','ibo','swh'):
            n=sum(v for (l,k),v in c.items() if l==lang)
            print(f'  {lang}: n={n} english={c[(lang,"english")]} native={c[(lang,"native")]} nonlatin={c[(lang,"nonlatin")]}')
    for w in ('holdout5','holdout4'):
        rows=[json.loads(l) for l in open(os.path.join(OUT,f'{w}_back.jsonl'),encoding='utf-8')]
        c=collections.Counter((r['lang'],classify(r['resp'])[0]) for r in rows if r.get('resp'))
        print(f'MiniMax {w}')
        for lang in ('amh','hau','yor','nya','xho','ibo','swh'):
            n=sum(v for (l,k),v in c.items() if l==lang)
            print(f'  {lang}: n={n} english={c[(lang,"english")]} native={c[(lang,"native")]} nonlatin={c[(lang,"nonlatin")]}')
