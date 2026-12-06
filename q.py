#!/usr/bin/env python3
"""grep-level finder over the corpus: q.py word [word...]   (all words must appear, case-insens., in from/to/cc/subject/body)
The corpus is the file named in maildata/CORPUS (one line, a file name inside maildata/). To search another
JSONL, give it first: q.py file.jsonl word [word...]. Stdlib only; runs the same on Windows and in WSL."""
import json,os,re,sys
sys.stdout.reconfigure(encoding='utf-8',errors='replace')  # a piped stdout on Windows defaults to cp1252
A=sys.argv[1:]
if A and A[0].lower().endswith('.jsonl'): F,A=A[0],A[1:]
else:
    M=os.path.join(os.path.dirname(os.path.abspath(__file__)),'maildata')
    F=os.path.join(M,open(os.path.join(M,'CORPUS'),encoding='utf-8').read().strip())
if not A: sys.exit(__doc__)
R=[json.loads(l) for l in open(F,encoding='utf-8')]; W=[w.lower() for w in A]; n=0
print(f"# corpus {os.path.basename(F)}: {len(R)} emails, newest {max(r['date'][:10] for r in R)}\n")
for r in sorted(R,key=lambda r:r['date']):
    hay=(r['from_name']+' '+r['from_email']+' '+' '.join(r['to']+r['cc'])+' '+r['subject']+' '+r['body']).lower()
    if all(w in hay for w in W):
        n+=1; i=max(0,r['body'].lower().find(W[0])); snip=re.sub(r'\s+',' ',r['body'][max(0,i-200):i+400])
        print(f"## {r['date'][:10]} | {r['from_name']} | {r['subject'][:80]}\n   to={r['to'][:3]} cc={len(r['cc'])}\n   …{snip}…\n")
print(f"# {n} match(es)")
