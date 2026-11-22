"""Independent recheck: recompute rates, paired differences and exact McNemar from the raw rows, and
re-score every Study 2 edit with a separate implementation of the perp rule (no harness import)."""
import glob, json
from math import comb
R="/home/admin/steer-by-words/runs"
def rows(pat):
    by={}
    for l in open(glob.glob(pat)[0]):
        r=json.loads(l); by.setdefault(r["edit_id"],{})[r["cond"]]=r
    return by
def mcnemar(b,c):
    n=b+c; k=min(b,c)
    return min(1.0, 2*sum(comb(n,i) for i in range(k+1))/2**n) if n else 1.0
def cmp(by,a,b):
    s=lambda e,c: by[e][c]["class"]=="success"
    n=len(by); ra=sum(s(e,a) for e in by)/n; rb=sum(s(e,b) for e in by)/n
    g=sum(s(e,b) and not s(e,a) for e in by); l=sum(s(e,a) and not s(e,b) for e in by)
    return round(100*ra,1),round(100*rb,1),round(100*(rb-ra),1),g,l,mcnemar(g,l)
S1=rows(f"{R}/rtx5080/study1/q8_0/*.jsonl"); G=rows(f"{R}/stage1_graph/q8_0/*.jsonl")
S2=rows(f"{R}/study2/test/*.jsonl"); V=rows(f"{R}/stage3_visual/q8_0/*.jsonl")
for name,by,pairs in (("Study1",S1,[("C0","C1"),("C1","C2"),("C3","C1")]),("Stage1",G,[("GN","GE"),("GR","GE")]),
                      ("Study2",S2,[("S0","S1"),("S1","S2"),("S3","S1"),("S4","S2")]),("Stage3",V,[("V0","V1"),("V2","V1")])):
    for a,b in pairs: print(name,len(by),a,"->",b,cmp(by,a,b))
# independent perp scorer for Study 2 (m=0,k=1)
def box(st):
    xs=[p[0] for s in st for p in s]; ys=[p[1] for s in st for p in s]; return [min(xs),min(ys),max(xs),max(ys)]
def holds(rel,B,A):
    bx,by=(B[0]+B[2])/2,(B[1]+B[3])/2; ax,ay=(A[0]+A[2])/2,(A[1]+A[3])/2; w,h=A[2]-A[0],A[3]-A[1]
    if rel in("left of","right of"):
        if B[3]<A[1] or B[1]>A[3]: return False
        return (bx<ax and A[0]-B[2]<=w) if rel=="left of" else (bx>ax and B[0]-A[2]<=w)
    if B[2]<A[0] or B[0]>A[2]: return False
    return (by>ay and B[1]-A[3]<=h) if rel=="above" else (by<ay and A[1]-B[3]<=h)
def cls(r):
    if not r["added"]: return "no_output"
    B=box(r["added"]); O=r["objects"]; A=next(o for o in O if o["id"]==r["anchor_id"])
    if holds(r["relation"],B,A["box"]): return "success"
    if any(holds(r["relation"],B,o["box"]) for o in O if o is not A and o["cat"]==A["cat"]): return "wrong_instance"
    if any(holds(r["relation"],B,o["box"]) for o in O if o["cat"]!=A["cat"]): return "wrong_object"
    return "wrong_direction"
n=bad=0
for e in S2.values():
    for r in e.values():
        n+=1; bad+= cls(r)!=r["class"]
print("Study 2 re-score:",n,"rows, disagreements:",bad)
# coverage: every edit has every condition; inputs unique per cond
for name,by,k in (("Study1",S1,4),("Stage1",G,3),("Study2",S2,5),("Stage3",V,3)):
    print(name,"edits",len(by),"complete",all(len(c)==k for c in by.values()))
