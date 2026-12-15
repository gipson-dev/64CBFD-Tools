"""Compare value origins, private spills and observable effects on every control-flow path."""
from tools.experiments.game_actor_ribbon_151d014c_match import *
from collections import Counter,defaultdict
from itertools import product
LABELS={}
def term(*t):
    if t not in LABELS:LABELS[t]=-1-len(LABELS)
    return LABELS[t]
def machine(ws,case,seen):
    # Signed term IDs distinguish symbolic inputs from unsigned words.
    # Stack, owner, display and allocated vertex storage are disjoint.
    r=[term('entry',i)for i in range(65)];r[0]=0;sp=0x51000000;r[29]=sp+328
    inputs=r[:];mem={};effects=[];reads=[];calls=0;index=0;loop=0;active,identity,matrix,allocated,normal,band=case
    def plus(x,y):
        if not y:return x
        if not x:return y
        if min(x,y)>=0:return (x+y)&0xffffffff
        return term('+',*sorted((x,y)))
    def store(p,n,v):
        if sp<=p<sp+352:
            assert p+n<=sp+352 and p%n==0
            mem[p,n]=v
        else:effects.append(('write',p,n,v))
    def load(p,n):
        if sp<=p<sp+352:return mem[p,n]
        if p>=0x80000000:e=0 if 0x800ab050<=p<=0x800ab068 else calls
        else:e=calls
        reads.append((p,n,e))
        return term('load',p,n,e)
    def op(i):
        w=ws[i];k=w>>26;a=w>>21&31;b=w>>16&31;c=w>>11&31;d=w>>6&31;fn=w&63;imm=w&65535
        signed=imm-65536*(imm>>15);src=r[a];rt=r[b];dest=None
        def mark(*key):
            seen[i].append(key)
        if not w:mark('nop');return
        if not k:
            dest=c
            if fn==37:v=src if rt==0 else term('or',*sorted([src,rt]))
            elif fn==33:v=plus(src,rt)
            elif fn==35:v=term('-',src,rt)
            elif fn in (0,3):v=term('shift',fn,rt,d)
            else:raise ValueError((i,hex(w)))
            mark('reg',fn,v)
        elif k==17:
            x,y=r[32+c],r[32+b]
            if a==4:dest=32+c;v=rt
            elif a==0:dest=b;v=x
            else:
                assert a==16
                dest=32+d
                if fn in (50,60):dest=64;v=term('cmp',fn,x,y)
                elif fn==6:v=x
                elif fn in (4,13):v=term('unary',fn,x)
                elif fn in (0,2):v=term('fp',fn,*sorted([x,y]))
                elif fn in (1,3):v=term('fp',fn,x,y)
                else:raise ValueError((i,hex(w)))
            mark('cp',a,fn if a==16 else 0,v)
        elif k in (9,13,15):
            dest=b
            if k==9:v=plus(src,signed&0xffffffff)
            elif k==15:v=imm<<16
            else:v=src|imm if src>=0 else term('ori',src,imm)
            mark('imm',k,v)
        else:
            p=plus(src,signed&0xffffffff)
            n={35:4,36:1,40:1,41:2,43:4,49:4,53:8,57:4,61:8}[k]
            if k in (35,36,49,53):
                v=load(p,n)
                if k==53:r[32+b],r[33+b]=v
                else:dest=(32 if k==49 else 0)+b
            else:
                v=(r[32+b],r[33+b])if k==61 else r[32+b]if k==57 else rt
                store(p,n,v)
            mark('mem',k,v)
        if dest is not None:
            assert dest!=0
            r[dest]=v
    def call(t):
        nonlocal calls
        counts={0x151d5d60:5,0x15143134:3,0x15144b34:1,0x15142b7c:3,0x15142e24:11,0x1513f4e4:3,0x15142c10:6,0x15142fbc:4,0x15143e64:1,0x15047d60:0}
        n=counts[t];args=[r[4+k] if k<4 else load(sp+4*k,4) for k in range(n)]
        if t==0x15047d60:args=[r[44]]
        if t==0x15143e64:
            assert args[0]==sp+244
            args.extend(load(sp+j,4)for j in (244,248,252))
        if t==0x151d5d60:
            assert args[3]==sp+320
            store(sp+320,4,term('vbase'))
        if t==0x15143134:
            assert args[1]==sp+(268 if calls==1 else 256)
            for j in (0,4,8):store(args[1]+j,4,term('point',calls,j))
        if 5<=calls<=8:
            p=args[9 if calls==5 else -1]
            assert p==sp+315
            args.append(load(p,1));store(p,1,term('sync',calls))
        effects.append(('call',t,*args))
        for u in [*range(1,16),24,25,31,*range(32,52),64]:r[u]=term('return',calls,u)
        for j in range(4):store(sp+j*4,4,term('home',calls,j))
        calls+=1
    while index<len(ws):
        i=index;w=ws[i];k=w>>26;a=w>>21&31;b=w>>16&31;imm=w&65535
        if k==3:
            t=0x10000000|((w&0x3ffffff)<<2)
            seen[i].append(('jal',t));op(i+1);call(t);index+=2
        elif w==0x03e00008:
            seen[i].append(('jr',r[31]));op(i+1)
            for u in (29,31,*range(16,24),28,30,*range(52,64)):assert r[u]==inputs[u],u
            effects.append(('result',r[2]))
            return effects,reads
        elif k in (4,5,20) or k==17 and a==8:
            if k==17:
                assert b in (0,2)
                test=('fp_branch',b,r[64])
                take=normal if i<210 else band!=0 if i<230 else band==2
            elif k==4 and a==b==0:test=('always',);take=True
            else:
                test=('branch',k,r[a],r[b])
                if i==469:
                    loop+=1
                    assert r[a]==loop and r[b]==6
                    take=loop<6
                else:take={27:not active,31:identity,38:matrix,50:allocated}[i]
            effects.append(test);seen[i].append(test)
            if take or not (k==20 or k==17 and b==2):op(i+1)
            index=(i+1+imm-65536*(imm>>15)) if take else i+2
        else:op(i);index+=1
    raise AssertionError(index)
def proof(raw,ref):
    cases=[(0,0,0,0,0,0),(1,0,0,0,0,0),(1,1,0,0,0,0),(1,1,1,0,0,0)]+[(1,1,1,1,a,b)for a,b in product(range(2),range(3))]
    m,n=defaultdict(list),defaultdict(list);total=0
    LABELS.clear()
    for case in cases:
        a,ar=machine(raw,case,m);b,br=machine(ref,case,n)
        if a!=b:
            print('first',next(((i,x,y) for i,(x,y) in enumerate(zip(a,b)) if x!=y),None))
            raise ValueError(case)
        # IDO reads D_800A4AC8[6] before [7]. These distinct, nonvolatile
        # words feed the same OR without an intervening write or call.
        if len(ar)>12:
            assert ar[12:14]==[(0x800a4ae0,4,8),(0x800a4ae4,4,8)]
            ar[12:14]=reversed(ar[12:14])
        assert ar==br,case
        total+=len(a)
    return m,n,total
