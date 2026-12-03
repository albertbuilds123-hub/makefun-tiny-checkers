# Tiny checkers engine: alpha-beta + transposition table + capture quiescence,
# iterative deepening to a fixed node budget. Practice Elo 1015 on trial-0.
import json,os,sys,urllib.request as R,urllib.error as E
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
J=[[] for _ in range(32)];S=[[] for _ in range(32)];B={}
for i in range(32):
 r=i//4;f=(i%4)*2+r%2
 for d,(dr,df) in enumerate(((1,1),(1,-1),(-1,1),(-1,-1))):
  a=(r+dr,f+df)
  if 0<=a[0]<8 and 0<=a[1]<8:
   j=a[0]*4+(a[1]-(a[0]%2))//2;S[i].append((j,d))
   l=(r+2*dr,f+2*df)
   if 0<=l[0]<8 and 0<=l[1]<8:
    k=l[0]*4+(l[1]-(l[0]%2))//2;J[i].append((j,k,d));B[(i,k)]=j
V=[[0]*32 for _ in range(5)]
for i in range(32):
 r=i//4;f=(i%4)*2+r%2;c=3-abs(2*f-7)//2
 V[3][i]=100+9*r+2*c+(10 if r==0 else 0)+(25 if r==6 else 0)
 V[4][i]=300+3*c+(4 if 2<=r<=5 else 0)
for i in range(32):V[1][i]=-V[3][31-i];V[0][i]=-V[4][31-i]
def ev(b,s):
 sc=0
 for i,p in enumerate(b):
  if p:sc+=V[p+2][i]
 return s*sc+2
def iscap(m):return any(abs((a//4)-(c//4))==2 for a,c in zip(m,m[1:]))
def jumps(b,i,s,p):
 out=[]
 for a,k,d in J[i]:
  if (abs(p)==2 or (d<2)==(s>0)) and b[a]*s<0 and b[k]==0:
   n=b[:];n[i]=0;n[a]=0;n[k]=p
   r=k//4
   if abs(p)==1 and ((s>0 and r==7) or (s<0 and r==0)):out.append((i,k))
   else:
    q=jumps(n,k,s,p)
    out+= [(i,)+m for m in q] if q else [(i,k)]
 return out
def gen(b,s):
 caps=[]
 for i,p in enumerate(b):
  if p*s>0:
   for m in jumps(b,i,s,p):caps.append(m)
 if caps:return caps
 ms=[]
 for i,p in enumerate(b):
  if p*s>0:
   for j,d in S[i]:
    if b[j]==0 and (abs(p)==2 or (d<2)==(s>0)):ms.append((i,j))
 return ms
def apply(b,m,s):
 n=b[:];p=n[m[0]];n[m[0]]=0
 for a,c in zip(m,m[1:]):
  if abs((a//4)-(c//4))==2:n[B[(a,c)]]=0
 r=m[-1]//4
 if abs(p)==1 and ((s>0 and r==7) or (s<0 and r==0)):p=2*s
 n[m[-1]]=p
 return n
N=[0];LIM=20000;TT={}
def neg(b,s,d,al,be,qd):
 N[0]+=1
 if N[0]>LIM:raise StopIteration
 a0=al;b0=be;key=(tuple(b),s);e=TT.get(key);bm=None
 if e and e[1]>=d:
  sc,ed,fl,bm=e
  if fl==0:return sc
  if fl==1:
   if sc>=be:return sc
   if sc>al:al=sc
  elif sc<=al:return sc
  elif sc<be:be=sc
 if d<=0:
  sc=ev(b,s)
  if sc>=be:return be
  if sc>al:al=sc
  if qd<=0:return al
  g2=gen(b,s)
  if not g2:return -99999
  ms=[m for m in g2 if iscap(m)]
  for m in ms:
   sc=-neg(apply(b,m,s),-s,0,-be,-al,qd-1)
   if sc>al:al=sc
   if al>=be:return be
  return al
 ms=gen(b,s)
 if not ms:return -99999
 if bm and bm in ms:ms.remove(bm);ms.insert(0,bm)
 ms.sort(key=lambda m:(-len(m),m))
 best=-999999;bb=None
 for m in ms:
  sc=-neg(apply(b,m,s),-s,d-1,-be,-al,qd)
  if sc>best:best=sc;bb=m
  if best>al:al=best
  if al>=be:break
 TT[key]=(best,d,0 if a0<best<b0 else 1 if best>=b0 else 2,bb)
 return best
def parse(pos):
 t=pos.split()
 return [(0,1,2,-1,-2)['.bBwW'.index(ch)] for ch in t[0]],1 if t[1]=='b' else -1
def sq(s):
 f=ord(s[0])-97;r=int(s[1])-1
 return r*4+(f-(r%2))//2
def fmt(m):
 return ''.join(chr(97+((i%4)*2+(i//4)%2))+str(i//4+1) for i in m)
def post(p,body):
 q=R.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with R.urlopen(q) as r:return json.load(r)
 except E.HTTPError as e:sys.exit(f"{p}: HTTP {e.code}")
def choose(pos,legal):
 b,s=parse(pos)
 L=[tuple(sq(m[i:i+2]) for i in range(0,len(m),2)) for m in legal]
 L.sort(key=lambda m:(-len(m),m))
 best=L[0];bs=-999999
 N[0]=0
 for d in range(2,10):
  try:
   cur=None;cs=-999999
   for m in L:
    sc=-neg(apply(b,m,s),-s,d-1,-999999,-cs if cs>-999999 else 999999,8)
    if sc>cs:cs=sc;cur=m
   best,bs=cur,cs
  except StopIteration:break
 return fmt(best)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
