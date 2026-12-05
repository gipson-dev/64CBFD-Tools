"""Unchanged pure integer terms and selected interpreter methods, with no task I/O."""
U=lambda v:v&0xffffffff
S16=lambda v:((v&65535)^32768)-32768
S32=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
class Symbols:
    def __init__(self):self.keys={};self.nodes={}
    def node(self,*key):
        if key not in self.keys:
            name='N'+str(len(self.keys));self.keys[key]=name;self.nodes[name]=key
        return self.keys[key]
    def parts(self,v):
        if isinstance(v,int):return {},U(v)
        key=self.nodes.get(v)
        return (dict(key[1]),key[2])if key and key[0]=='ADD'else({v:1},0)
    def add(self,a,b=0,factor=1):
        aa,ac=self.parts(a);bb,bc=self.parts(b)
        for atom,n in bb.items():aa[atom]=U(aa.get(atom,0)+factor*n)
        aa={k:v for k,v in aa.items()if v};c=U(ac+factor*bc)
        if not aa:return c
        if not c and len(aa)==1 and next(iter(aa.values()))==1:return next(iter(aa))
        return self.node('ADD',tuple(sorted(aa.items())),c)
    def equal(self,a,b):
        if a==b:return True
        if isinstance(a,int)and isinstance(b,int):return False
        aa,c=self.parts(self.add(a,b,-1))
        if not aa:return not c
        return self.node('EQ',*sorted((a,b),key=str))
    def inverse(self,v):
        if isinstance(v,bool):return not v
        key=self.nodes.get(v)
        return key[1]if key and key[0]=='NOT'else self.node('NOT',v)

class NeedChoice(Exception):pass

class PriorMachine:
    def __init__(self,code,s,choices,phase=0):
        self.code=code;self.s=s;self.choices=choices;self.i=0;self.h=0x1000000+phase;self.steps=0;self.visits=set()
        self.r=[s.node('GPR-ENTRY',j)for j in range(32)];self.r[0]=0;self.r[4]=s.node('commands');self.r[29]=self.h;self.r[31]=s.node('ROOT-RETURN');self.initial_r=self.r[:]
        self.f=[s.node('FPR-ENTRY',j)for j in range(32)];self.initial_f=self.f[:];self.fcsr=s.node('ENTRY-FCSR');self.cc=s.node('ENTRY-CC');self.hi=s.node('ENTRY-HI');self.lo=s.node('ENTRY-LO')
        self.private={self.h+j:s.node('PRIVATE-ENTRY',j)for j in range(-40,0,4)};self.memory=s.node('PUBLIC-ENTRY');self.trace=[];self.calls=[]

    def lt(self,a,b):return S32(a)<S32(b)if isinstance(a,int)and isinstance(b,int)else self.s.node('SLT',a,b)

    def bool32(self,v):return int(v)if isinstance(v,bool)else self.s.node('BOOL32',v)

    def equal(self,a,b):
        for x,y in((a,b),(b,a)):
            key=self.s.nodes.get(x)
            if key and key[0]=='BOOL32'and isinstance(y,int)and y in(0,1):return key[1]if y else self.s.inverse(key[1])
        return self.s.equal(a,b)

    def choose(self,pred):
        if isinstance(pred,bool):return pred
        key=self.s.nodes.get(pred)
        if key and key[0]=='NOT':return not self.choose(key[1])
        if pred not in self.choices:raise NeedChoice(pred)
        return self.choices[pred]

    def mask(self,v,n):return v&n if isinstance(v,int)else self.s.node('AND',v,n)

    def execute(self,i):
        self.visits.add(i);w=self.code[i];op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63;imm=S16(w)
        if not w:pass
        elif op==9:self.r[rt]=self.s.add(self.r[rs],imm)
        elif op==15:self.r[rt]=(w&65535)<<16
        elif op==10:self.r[rt]=self.bool32(self.lt(self.r[rs],imm))
        elif op==12:self.r[rt]=self.mask(self.r[rs],w&65535)
        elif op==13:self.r[rt]=U(self.r[rs]|(w&65535))if isinstance(self.r[rs],int)else self.s.node('OR',self.r[rs],w&65535)
        elif op==0 and fn==0:self.r[rd]=self.s.add(0,self.r[rt],1<<(w>>6&31))
        elif op==0 and fn in(33,35):self.r[rd]=self.s.add(self.r[rs],self.r[rt],1 if fn==33 else-1)
        elif op==0 and fn==37:
            a,b=self.r[rs],self.r[rt]
            if a==0:self.r[rd]=b
            elif b==0:self.r[rd]=a
            elif isinstance(a,int)and isinstance(b,int):self.r[rd]=U(a|b)
            else:self.r[rd]=self.s.node('OR',*sorted((a,b),key=str))
        elif op in(35,36):self.r[rt]=self.load(self.s.add(self.r[rs],imm),4 if op==35 else 1)
        elif op in(40,43):self.store(self.s.add(self.r[rs],imm),self.r[rt],1 if op==40 else 4)
        elif op==17 and rs==4:self.f[rd]=self.r[rt]
        elif op==57:self.store(self.s.add(self.r[rs],imm),self.f[rt])
        else:raise AssertionError(('Unsupported',i,hex(w)))
        self.r[0]=0

    def observation(self):return self.memory,self.private,self.trace,self.calls,self.r[2],self.fcsr,self.cc,self.hi,self.lo
