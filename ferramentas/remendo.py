# remendo.py cria <velho> <novo> <saida> | aplica <velho> <remendo> <novo>
import sys,json,gzip,hashlib,struct
m,*a=sys.argv[1:]
def mapa(p):
    f=json.loads(gzip.open(p+".blockmap").read())["files"][0]; o=f.get("offset",0); r=[]
    for c,s in zip(f["checksums"],f["sizes"]): r.append((c,o,s)); o+=s
    return r
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        while b:=f.read(1<<22): h.update(b)
    return h.hexdigest()
if m=="cria":
    v,n,s=a; V={(c,z):o for c,o,z in mapa(v)}; ops=[]; N=mapa(n)
    for c,o,z in N:
        k=V.get((c,z)); t="n" if k is None else "v"; p=o if k is None else k
        if ops and ops[-1][0]==t and ops[-1][1]+ops[-1][2]==p: ops[-1][2]+=z
        else: ops.append([t,p,z])
    H=json.dumps(dict(ops=ops,velho=sha(v),novo=sha(n))).encode()
    with open(s,"wb") as f,open(n,"rb") as g:
        f.write(struct.pack("<I",len(H))+H)
        for t,p,z in ops:
            if t=="n": g.seek(p); f.write(g.read(z))
    print("remendo MB",round(sum(z for t,_,z in ops if t=="n")/1e6))
else:
    v,r,n=a
    with open(r,"rb") as f,open(v,"rb") as g,open(n,"wb") as w:
        d=json.loads(f.read(struct.unpack("<I",f.read(4))[0])); assert sha(v)==d["velho"]
        for t,p,z in d["ops"]:
            if t=="v": g.seek(p)
            q=g if t=="v" else f
            while z: b=q.read(min(z,1<<22)); assert b; w.write(b); z-=len(b)
    assert sha(n)==d["novo"]; print("OK",d["novo"])
