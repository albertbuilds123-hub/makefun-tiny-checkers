# Checkers engine v2: alpha-beta + transposition table, repetition-aware.
# King 160 (1.6 men), men stay back, trade-down bonus, no depth cap, 20k nodes.
import json,os,sys,urllib.request as R,urllib.error as E
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
# board: 32 dark squares; i -> rank i//4, file (i%4)*2+i//4%2
# pieces: 1 black man, 2 black king, -1 white man, -2 white king
def nb(i,dr,df):
 r=i//4;f=i%4*2+r%2
 a,b=r+dr,f+df
 return a*4+(b-a%2)//2 if 0<=a<8 and 0<=b<8 else -1
D=((1,1),(1,-1),(-1,1),(-1,-1))
# MV[p+2][i]: (step, landing) pairs; men forward only, kings all four ways
MV=[[[(nb(i,dr,df),nb(i,2*dr,2*df)) for dr,df in (D if abs(p)==2 else D[:2] if p>0 else D[2:]) if nb(i,dr,df)>=0] for i in range(32)] for p in range(-2,3)]
# piece-square values, indexed [piece+2]: man ~100 (home + centre), king 160
def man(r,f):
 c=6-abs(2*f-7)//2*2
 return 100-2*r+c+20*(r==0)
PS=[]
for i in range(32):
 r=i//4;f=i%4*2+r%2
 c=6-abs(2*f-7)//2*2
 PS.append([-(160+c),-man(7-r,f),0,man(r,f),160+c])
def ev(b,s):
 v=0
 for i,p in enumerate(b):
  if p:v+=PS[i][p+2]
 n=32-b.count(0)
 return s*(v+v*3//n)+3
def jumps(b,i,p):
 out=[]
 for a,k in MV[p+2][i]:
  if k>=0 and b[a]*p<0 and b[k]==0:
   if abs(p)==1 and k//4==(7 if p>0 else 0):
    out.append((i,k))
   else:
    n=b[:];n[i]=0;n[a]=0
    q=jumps(n,k,p)
    out.extend((i,)+m for m in q) if q else out.append((i,k))
 return out
def gen(b,s):
 caps=[]
 for i,p in enumerate(b):
  if p*s>0:caps+=jumps(b,i,p)
 if caps:return caps,True
 qui=[]
 for i,p in enumerate(b):
  if p*s>0:qui+=[(i,a) for a,k in MV[p+2][i] if b[a]==0]
 return qui,False
def apply(b,m,s):
 n=b[:];p=n[m[0]];n[m[0]]=0
 a=m[0]
 for c in m[1:]:
  if abs(a-c)>5:n[(a+c+(a//4&1))//2]=0
  a=c
 if abs(p)==1 and a//4==(7 if s>0 else 0):p=2*s
 n[a]=p
 return n
N=[0];TT={};H={};G={}
def neg(b,s,d,al,be):
 N[0]+=1
 if N[0]>20000:raise StopIteration
 key=(tuple(b),s)
 if key in G:return 0
 a0=al;b0=be
 e=TT.get(key);bm=None
 if e:
  sc,ed,fl,bm=e
  if ed>=d and (fl==0 or fl==1 and sc>=be or fl==2 and sc<=al):return sc
 ms,cap=gen(b,s)
 if not ms:return -90000-d
 if d<=0 and not cap:return ev(b,s)
 ms.sort(key=lambda m:(m!=bm,-len(m),-H.get(m,0)))
 best=-999999;bb=None
 for m in ms:
  sc=-neg(apply(b,m,s),-s,d-1,-be,-al)
  if sc>best:best,bb=sc,m
  if best>al:al=best
  if al>=be:
   H[m]=H.get(m,0)+d*d
   break
 TT[key]=(best,d,0 if a0<best<b0 else 1 if best>=b0 else 2,bb)
 return best
def parse(pos):
 t=pos.split()
 return [(0,1,2,-1,-2)['.bBwW'.index(ch)] for ch in t[0]],1 if t[1]=='b' else -1
def fmt(m):
 return ''.join(chr(97+i%4*2+i//4%2)+str(i//4+1) for i in m)
def post(p,body):
 q=R.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with R.urlopen(q) as r:return json.load(r)
 except E.HTTPError as e:sys.exit(f"{p}: HTTP {e.code}")
def choose(pos,legal):
 b,s=parse(pos)
 k=(tuple(b),s)
 z=b.count(0)
 if z!=G.get(0):
  G.clear();G[0]=z
 TT.clear();H.clear();N[0]=0
 G.pop(k,0)
 try:
  for d in range(1,99):
   neg(b,s,d,-999999,999999)
 except StopIteration:
  pass
 G[k]=1
 m=TT[k][3]
 G[(tuple(apply(b,m,s)),-s)]=1
 m=fmt(m)
 return m if m in legal else legal[0]
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  g=post("/move",{"game":g["game"],"move":choose(g["position"],g["legal_moves"])})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
