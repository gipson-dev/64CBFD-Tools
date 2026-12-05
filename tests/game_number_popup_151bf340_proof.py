"""Symbolic arbitrary-byte frame/heap proof of the closed scheduling regions.

All globals and escaped descriptor bytes may change at the opaque model call.
The raw and retail call interfaces, private memory and saved roles must agree.
Unpassed volatile registers, interrupted prefixes and hardware timing are outside
the raw-C claim. Normalized instructions are separately literal retail.
"""
import json
from tools.experiments import game_number_popup_151bf340_match as p
from tools.tests.game_number_popup_151bf340_programs import streams
U=lambda n:n&0xffffffff
MODEL,COPY=0x15157010,0x10022ec0
VIEW=0x800d2458
SP,STATE,CHILD=('base','SP'),('base','STATE'),('base','MODEL')
imm=lambda w:((w&65535)^32768)-32768

def add(a,b):
    if b==0:return a
    if a==0:return b
    if isinstance(a,int) and isinstance(b,int):return U(a+b)
    if isinstance(a,int):a,b=b,a
    assert isinstance(b,int),(a,b)
    if isinstance(a,tuple) and a[0]=='add':return add(a[1],a[2]+b)
    return ('add',a,b)

def stack_offset(a):
    if a==SP:return 0
    if isinstance(a,tuple) and a[:2]==('add',SP):return a[2]
    return None

def split(value,n):
    if isinstance(value,int):return tuple((value>>(8*(n-1-i)))&255 for i in range(n))
    if isinstance(value,tuple) and value[0]=='concat' and len(value[1])==n:return value[1]
    return tuple(('byte',value,8*(n-1-i)) for i in range(n))

def combine(values):
    if all(isinstance(v,int) for v in values):
        result=0
        for v in values:result=(result<<8)|v
        return result
    if len(values)==1:return values[0]
    if all(isinstance(v,tuple) and v[0]=='byte' and v[1]==values[0][1] and v[2]==8*(len(values)-1-i) for i,v in enumerate(values)):return values[0][1]
    return ('concat',tuple(values))

class Memory:
    def __init__(self,view):self.epoch=0;self.data={VIEW:view}
    def byte(self,a):
        if a in self.data:return self.data[a]
        return ('initial-private',a) if stack_offset(a) is not None else ('public-byte',self.epoch,a)
    def get(self,a,n):return combine(tuple(self.byte(add(a,i)) for i in range(n)))
    def put(self,a,n,value):
        for i,v in enumerate(split(value,n)):self.data[add(a,i)]=v
    def havoc_model(self):
        self.epoch+=1;self.data={a:v for a,v in self.data.items() if stack_offset(a) is not None}
        for offset in range(244,332):self.data[add(SP,offset)]=('escaped-model-byte',self.epoch,offset)
    def state(self):return self.epoch,self.data

class Machine:
    def __init__(self,words,view=0,child=False,index=0):
        self.words=words;self.r=[('GPR',i) for i in range(32)];self.r[0]=0;self.r[29]=SP;self.r[21]=STATE;self.r[22]=('selector-u8',);self.r[23]=('owner-s32',)
        self.f=[('FPR-bits',i) for i in range(32)];self.mem=Memory(view);self.calls=[];self.reads=[];self.fcsr=('FCSR',);self.child=child;self.index=index;self.pc=None;self.hi=('HI',);self.lo=('LO',)
    def get(self,address,n):
        value=self.mem.get(address,n)
        if stack_offset(address) is None:self.reads.append((address,n,value))
        return value
    def execute(self,w):
        op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63;a,b=self.r[rs],self.r[rt]
        if not w:return
        if op==9:self.r[rt]=add(a,imm(w))
        elif op==15:self.r[rt]=U((w&65535)<<16)
        elif op==13:assert isinstance(a,int);self.r[rt]=a|(w&65535)
        elif op==12:assert isinstance(a,int);self.r[rt]=a&(w&65535)
        elif op==10:assert isinstance(a,int);self.r[rt]=int(((a^0x80000000)-0x80000000)<imm(w))
        elif op==0 and fn==37:
            assert a==0 or b==0 or isinstance(a,int) and isinstance(b,int),(a,b);self.r[rd]=b if a==0 else a if b==0 else a|b
        elif op==0 and fn==33:self.r[rd]=add(a,b)
        elif op==0 and fn==0:assert isinstance(b,int);self.r[rd]=U(b<<(w>>6&31))
        elif op in(35,36):self.r[rt]=self.get(add(a,imm(w)),4 if op==35 else 1)
        elif op in(40,41,43):self.mem.put(add(a,imm(w)),{40:1,41:2,43:4}[op],b)
        elif op==17 and rs==4:self.f[rd]=b
        elif op==49:self.f[rt]=self.get(add(a,imm(w)),4)
        elif op==57:self.mem.put(add(a,imm(w)),4,self.f[rt])
        else:raise AssertionError(('Unsupported regional instruction',hex(w),self.pc))
        self.r[0]=0
    def hook(self,target,at):
        n=8 if target==MODEL else 3;args=tuple(self.r[4+i] if i<4 else self.mem.get(add(SP,4*i),4) for i in range(n))
        if target==MODEL:
            assert args==(add(SP,244),0,0x3f800000,0,0,20,('selector-u8',),('owner-s32',)),args
            snapshot=tuple(self.mem.byte(add(SP,i)) for i in range(244,332));transform=tuple(self.mem.byte(add(SP,i)) for i in range(224,244));self.calls.append((target,args,snapshot,transform,self.fcsr));self.mem.havoc_model();answer=CHILD if self.child else 0
        else:
            assert target==COPY and args==(add(CHILD,288),add(SP,224),20),args
            data=tuple(self.mem.byte(add(args[1],i)) for i in range(20));self.calls.append((target,args,data,self.fcsr))
            for i,value in enumerate(data):self.mem.data[add(args[0],i)]=value
            answer=args[0]
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=('call-clobber',at,'GPR',r)
        self.r[2]=answer
        for i in range(20):self.f[i]=('call-clobber',at,'FPR',i)
        for i in range(4*n):self.mem.data[add(SP,i)]=('call-argument-home',at,i)
        self.fcsr=('call-FCSR',at);self.hi=('call-HI',at);self.lo=('call-LO',at)
    def run(self,start,end):
        pc=start;steps=0
        while start<=pc<end:
            self.pc=pc;w=self.words[pc];op,rs,rt=w>>26,w>>21&31,w>>16&31;steps+=1;assert steps<600
            if op in(4,5):
                a,b=self.r[rs],self.r[rt];take=(a==b) if op==4 else(a!=b);self.execute(self.words[pc+1]);pc=pc+1+imm(w) if take else pc+2
            elif op==2:
                target=((p.ENTRY+pc*4+4)&0xf0000000)|((w&0x3ffffff)<<2);self.execute(self.words[pc+1]);pc=(target-p.ENTRY)//4
            elif op==3:
                target=((p.ENTRY+pc*4+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*(pc+2);self.execute(self.words[pc+1]);self.hook(target,pc);pc+=2
            else:self.execute(w);pc+=1
        self.pc=pc;return self
    def ABI(self):return(tuple(self.r[i] for i in (*range(16,24),26,27,28,29,30,31)),self.f[20:],self.mem.state(),self.calls,self.fcsr,self.hi,self.lo,self.pc)
    def all_state(self):return self.r,self.f,self.mem.state(),self.calls,self.fcsr,self.hi,self.lo,self.pc

def prove(original,raw):
    model=glyph=footer=0;read_order_differences=0
    for view in range(256):
        for child in(False,True):
            a,b=Machine(original,view,child).run(70,174),Machine(raw,view,child).run(70,174)
            assert a.ABI()==b.ABI(),('Model boundary',view,child)
            assert a.reads==b.reads,('Model public read order',view,child,a.reads,b.reads)
            model+=1
        for tens in(0,1,0xffffffff):
            a,b=Machine(original,view),Machine(raw,view)
            for m in(a,b):m.r[17]=VIEW;m.r[18]=0x200004;m.mem.put(add(SP,336),4,tens)
            a.run(174,259);b.run(174,259)
            assert a.ABI()==b.ABI(),('Glyph boundary',view,tens)
            assert a.reads==b.reads,('Glyph public read order',view,tens,a.reads,b.reads)
            glyph+=1
    for index in range(256):
        a,b=Machine(original),Machine(raw)
        for m in(a,b):m.r[16]=index;m.r[17]=index*4;m.r[2]=('glyph-result',)
        a.run(293,300);b.run(293,300)
        assert a.all_state()==b.all_state(),('Complete footer state',index)
        footer+=1
    return dict(symbolic_model_cases=model,symbolic_glyph_cases=glyph,symbolic_footer_cases=footer,all256_viewport_byte_values_and_zero_nonzero_digit_paths=True,arbitrary_initial_frame_padding_global_vectors_and_scale_words=True,opaque_model_call_public_and_escaped_descriptor_havoc=True,whole_private_and_public_memory_calls_saved_roles_FP_context_equal=True,public_read_order_equal=True,complete_footer_register_memory_and_control_state_equal=True,unpassed_volatile_registers_or_raw_interrupted_prefixes_not_claimed=True)

def main():
    original,raw,normal=streams();report=prove(original,raw)
    changes=[]
    def locate(lo,hi,condition):return next(i for i in range(lo,hi) if condition(raw[i]))
    changes.append(('wrong-model-width',locate(70,166,lambda w:w>>26==9 and w>>21&31==0 and w&65535==56),lambda w:(w&~65535)|57))
    changes.append(('wrong-captured-transform',locate(70,166,lambda w:w>>26==57 and w>>21&31==29 and w&65535==236),lambda w:(w&~65535)|232))
    changes.append(('wrong-model-slot',locate(168,174,lambda w:w>>26==43 and w>>21&31==21 and w&65535==0),lambda w:(w&~65535)|4))
    changes.append(('wrong-glyph-alpha',locate(174,257,lambda w:w>>26==9 and w>>21&31==0 and w&65535==128),lambda w:(w&~65535)|127))
    changes.append(('wrong-glyph-store',locate(293,300,lambda w:w>>26==43),lambda w:(w&~65535)|8))
    changes.append(('wrong-counter-wrap',locate(293,300,lambda w:w>>26==12),lambda w:(w&~65535)|65535))
    changes.append(('wrong-loop-limit',locate(293,300,lambda w:w>>26==10),lambda w:(w&~65535)|1))
    controls=[]
    for name,at,edit in changes:
        damaged=list(raw);damaged[at]=edit(damaged[at])
        try:prove(original,damaged)
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective semantic control',name))
    report['effective_semantic_controls']=controls
    report.update(source_installed=False,matching_credit=0)
    (p.O/'symbolic-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
