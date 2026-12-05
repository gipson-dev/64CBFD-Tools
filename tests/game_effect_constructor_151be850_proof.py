"""Arbitrary-byte constructor correspondence under typed opaque callbacks.

FP operations and their environment are uninterpreted transitions. This checks
their exact operand/order correspondence without claiming R4300 trap behavior.
The symbolic regions use disjoint valid position, globals, frame and output.
"""
import itertools,json
from tools.experiments import game_effect_constructor_151be850_match as p
from tools.tests import game_effect_constructor_151be850_execution as e
from tools.tests.game_effect_constructor_151be850_programs import streams
U=lambda n:n&0xffffffff

def split(v,n):
    if isinstance(v,int):return tuple(v>>8*(n-1-i)&255 for i in range(n))
    if isinstance(v,tuple)and v[0]=='concat'and len(v[1])==n:return v[1]
    return tuple(('byte',v,8*(n-1-i))for i in range(n))
def combine(v):
    if all(isinstance(x,int)for x in v):
        out=0
        for x in v:out=(out<<8)|x
        return out
    if len(v)==1:return v[0]
    if all(isinstance(x,tuple)and x[0]=='byte'and x[1]==v[0][1]and x[2]==8*(len(v)-1-i)for i,x in enumerate(v)):return v[0][1]
    return ('concat',tuple(v))

class Machine:
    def __init__(self,words,mode,flag,state,scene,created,homes):
        self.words=words;self.mode,self.flag,self.state,self.scene,self.created,self.homes=mode,flag,state,scene,created,homes
        self.home=0x100000;self.frame=self.home-200;self.r=[('initial-GPR',i)for i in range(32)];self.r[0]=0;self.r[29]=self.home;self.r[31]=0xdead0000
        self.r[4:8]=[e.POSITION,('angle-word',),('field64-word',),flag];self.f=[('initial-FPR',i)for i in range(32)];self.initial_r=self.r[:];self.initial_f=self.f[:]
        self.mem={};self.epoch=0;self.calls=[];self.fp_ops=[];self.fcsr=('initial-FCSR',)
        self.put(self.home+16,mode,4);self.put(self.home+20,255,4);self.put(self.home+24,1,4);self.put(e.STATEPTR,e.STATE,4);self.put(e.STATE+25,state,1);self.put(e.SCENE,scene,4)
    def byte(self,a):return self.mem.get(a,('initial-byte',a))
    def get(self,a,n):assert isinstance(a,int),(a,n);return combine(tuple(self.byte(a+i)for i in range(n)))
    def put(self,a,v,n):
        assert isinstance(a,int),(a,n)
        for i,b in enumerate(split(v,n)):self.mem[a+i]=b
    def fp(self,a,b,fn):
        self.fp_ops.append((fn,a,b,self.fcsr));v=('FP-result',fn,a,b,self.fcsr);self.fcsr=('FP-state',fn,a,b,self.fcsr);return v
    def execute(self,w):
        if not w:return
        op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=((w&65535)^32768)-32768;a,b=self.r[rs],self.r[rt]
        if op==9:assert isinstance(a,int);self.r[rt]=U(a+imm)
        elif op==15:self.r[rt]=(w&65535)<<16
        elif op in(12,13):assert isinstance(a,int);self.r[rt]=(a&(w&65535))if op==12 else(a|(w&65535))
        elif op==10:assert isinstance(a,int);self.r[rt]=int((a^0x80000000)-0x80000000<imm)
        elif op==0 and fn==37:
            assert a==0 or b==0 or isinstance(a,int)and isinstance(b,int);self.r[rd]=b if a==0 else a if b==0 else a|b
        elif op==0 and fn==33:assert isinstance(a,int)and isinstance(b,int);self.r[rd]=U(a+b)
        elif op in(35,36):self.r[rt]=self.get(U(a+imm),4 if op==35 else 1)
        elif op in(40,41,43):self.put(U(a+imm),b,{40:1,41:2,43:4}[op])
        elif op==38:
            address=U(a+imm);n=(address&3)+1;old=split(b,4);self.r[rt]=combine(old[:4-n]+tuple(self.byte((address&~3)+i)for i in range(n)))
        elif op==46:
            address=U(a+imm);n=(address&3)+1;v=split(b,4)
            for i,x in enumerate(v[4-n:]):self.mem[(address&~3)+i]=x
        elif op==49:self.f[rt]=self.get(U(a+imm),4)
        elif op==57:self.put(U(a+imm),self.f[rt],4)
        elif op==17 and rs==4:self.f[rd]=b
        elif op==17 and rs==0:self.r[rt]=self.f[rd]
        elif op==17 and rs==16 and fn in(0,1,2,13):self.f[fd]=self.fp(self.f[rd],self.f[rt]if fn!=13 else 0,fn)
        else:raise AssertionError(('Unsupported symbolic instruction',hex(w)))
        self.r[0]=0
    def hook(self,t):
        n={e.INIT:1,e.QUERY:2,e.POLAR:4,e.FACTORY:8,e.FALLBACK:9,e.COPY:3}[t]
        a=[self.r[4+i]if i<4 else self.get(self.r[29]+4*i,4)for i in range(n)]
        if t==e.POLAR:a[:2]=self.f[12],self.f[14]
        if t==e.FALLBACK:a[0]=self.f[12]
        packet=tuple(self.byte(a[0]+i)for i in range(88))if t==e.FACTORY else tuple(self.byte(a[1]+i)for i in range(24))if t==e.COPY else None
        self.calls.append((t,tuple(a),packet,self.fcsr));ordinal=len(self.calls)
        if t in(e.INIT,e.QUERY,e.POLAR):
            # Each unpassed public byte is independently fresh. The concrete
            # branch selectors remain explicit path parameters.
            for base,count in((e.POSITION,12),(e.KINDS,3),(e.SCALE,4)):
                for i in range(count):self.mem[base+i]=('callback-byte',ordinal,base+i)
            self.put(e.STATE+25,self.state,1);self.put(e.SCENE,self.scene,4)
            if self.homes and t in(e.QUERY,e.POLAR):self.put(self.home+12,self.flag^255,4);self.put(self.home+16,(self.mode+1)%3,4)
        if t==e.POLAR:
            for i in range(12):self.mem[a[3]+i]=('polar-output-byte',i)
        if t==e.FACTORY:
            for i in range(108):self.mem[a[0]-20+i]=('escaped-construction-byte',i)
        if t==e.COPY:
            for i,v in enumerate(packet):self.mem[a[0]+i]=v
        result=e.SURFACE if t==e.QUERY else e.OUTPUT if self.created else 0
        if t not in(e.FACTORY,e.FALLBACK,e.QUERY):result=('opaque-result',ordinal)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=('callback-GPR',ordinal,i)
        self.r[2]=result
        for i in range(20):self.f[i]=('callback-FPR',ordinal,i)
        for i in range(16):self.mem[self.r[29]+i]=('callback-home-byte',ordinal,i)
        self.fcsr=('callback-FCSR',ordinal)
    def run(self):
        pc=0
        for _ in range(500):
            w=self.words[pc];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op in(4,5):
                a,b=self.r[rs],self.r[rt];assert isinstance(a,int)and isinstance(b,int),('Symbolic branch',pc,a,b)
                take=(a==b)if op==4 else(a!=b);self.execute(self.words[pc+1]);off=((w&65535)^32768)-32768;pc=pc+1+off if take else pc+2
            elif op==3:
                t=((p.ENTRY+4*pc+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*(pc+2);self.execute(self.words[pc+1]);self.hook(t);pc+=2
            elif op==0 and w&63==8:
                assert self.r[rs]==0xdead0000;self.execute(self.words[pc+1]);return self
            else:self.execute(w);pc+=1
        raise AssertionError('Symbolic instruction budget')
    def state_key(self):
        return(self.r[2],tuple(self.r[i]for i in(*range(16,24),26,27,28,29,30,31)),self.f[20:],self.fcsr,self.fp_ops,self.calls,self.mem)

def main():
    original,raw,normal=streams();count=0
    for args in itertools.product((0,1,2,3,255),(0,1,255),(0,4),(0,7),(0,1),(False,True)):
        a,b,n=[Machine(w,*args).run()for w in(original,raw,normal)]
        assert a.state_key()==b.state_key()==n.state_key(),('Symbolic correspondence',args)
        assert all(a.r[i]==a.initial_r[i]for i in(*range(16,24),26,27,28,29,30,31))and a.f[20:]==a.initial_f[20:]
        count+=1
    row=dict(symbolic_paths=count,executions=3*count,arbitrary_initial_private_and_public_bytes=True,arbitrary_float_words_and_uninterpreted_FP_environment_transitions=True,arbitrary_live_callback_position_kind_scale_bytes=True,arbitrary_escaped108byte_factory_havoc=True,complete_call_packets_payload_memory_result_saved_roles_and_FP_sequence_equal=True,source_extra_empty_word_only_removed=True,disjoint_valid_position_globals_frame_output_domain=True,raw_fault_prefix_and_hardware_FP_traps_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'symbolic-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
