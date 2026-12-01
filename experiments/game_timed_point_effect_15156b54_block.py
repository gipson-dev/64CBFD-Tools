"""Symbolic ordinary-object proof of register, schedule and private-stack layout.

Every branch path is enumerated with symbolic public bytes, RNG results, GPRs,
and FP bit patterns. Calls may replace public memory and all volatile registers.
The exact header/position addresses and all six header bytes are observations.
No portable-C claim for undefined floating casts/division, asynchronous memory,
or fault-prefix equivalence is made. The target's original BREAK is retained.
"""
import csv,io,itertools,json,struct,subprocess
from tools.experiments import game_timed_point_effect_15156b54_compile as r
from tools.experiments import game_timed_point_effect_15156b54_packet as target_packet

def add(a,b):
    if isinstance(a,int)and isinstance(b,int):return (a+b)&0xFFFFFFFF
    if isinstance(a,tuple)and a[0]=='S'and isinstance(b,int):return ('S',a[1]+s32(b))
    if isinstance(b,tuple)and b[0]=='S'and isinstance(a,int):return add(b,a)
    args=[];constant=0
    for v in(a,b):
        for x in(v[1]if isinstance(v,tuple)and v[0]=='ADD'else(v,)):
            if isinstance(x,int):constant=(constant+x)&0xFFFFFFFF
            else:args.append(x)
    if constant:args.append(constant)
    args=tuple(sorted(args,key=repr))
    return 0 if not args else args[0]if len(args)==1 else('ADD',args)
def s32(n):return ((n&0xFFFFFFFF)^0x80000000)-0x80000000
def mask(v,n):return v&((1<<n)-1)if isinstance(v,int)else('LOW',n,v)
def byte(v,i,n):return (v>>(8*(n-i-1)))&255 if isinstance(v,int)else('BYTE',n-i-1,v)
def combine(values):
    if all(isinstance(v,int)for v in values):return int.from_bytes(bytes(values),'big')
    n=len(values)
    if all(isinstance(v,tuple)and v[0]=='BYTE'and v[1]==n-i-1 and v[2]==values[0][2]for i,v in enumerate(values)):
        return mask(values[0][2],8*n)if n<4 else values[0][2]
    return ('BE',tuple(values))
def signed(v,n):return ((v^(1<<(n-1)))-(1<<(n-1)))if isinstance(v,int)else('SIGNED',n,v)
def eq(a,b):return ('EQ',tuple(sorted((a,b),key=repr)))
class Symbolic:
    def __init__(self,words,choices):
        self.words=words;self.choices=iter(choices);self.r=[('G',i)for i in range(32)];self.r[0]=0
        self.r[4]=('OWNER',);self.r[29]=('S',0);self.initial=self.r[:]
        self.f=[('F',i)for i in range(32)];self.hi=self.lo=None;self.condition=None
        self.stack={};self.public={};self.epoch=0;self.events=[];self.path=[];self.calls=0;self.pc=0
    def get(self,p,n,record=True):
        stack=isinstance(p,tuple)and p[0]=='S';data=self.stack if stack else self.public
        values=[data.get(add(p,i),('INITIAL_STACK',add(p,i))if stack else('PUBLIC',self.epoch,add(p,i)))for i in range(n)]
        v=combine(values)
        if record and not stack:self.events.append(('R',p,n,v))
        return v
    def put(self,p,v,n,record=True):
        stack=isinstance(p,tuple)and p[0]=='S';data=self.stack if stack else self.public
        for i in range(n):data[add(p,i)]=byte(v,i,n)
        if record and not stack:self.events.append(('W',p,n,mask(v,n*8)))
    def instruction(self,w):
        op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
        imm=((w&65535)^32768)-32768;a,b=self.r[rs],self.r[rt]
        if w==0:return
        if op==9:self.r[rt]=add(a,imm)
        elif op==15:self.r[rt]=(w&65535)<<16
        elif op in(35,33,36,49):
            n=1 if op==36 else 2 if op==33 else 4;v=self.get(add(a,imm),n)
            if op==49:self.f[rt]=v
            else:self.r[rt]=signed(v,16)if op==33 else v
        elif op in(40,41,43):self.put(add(a,imm),b,{40:1,41:2,43:4}[op])
        elif op==0:
            if fn==37:assert b==0;self.r[rd]=a
            elif fn==33:self.r[rd]=add(a,b)
            elif fn==35:self.r[rd]=(a-b)&0xFFFFFFFF if isinstance(a,int)and isinstance(b,int)else('SUB32',a,b)
            elif fn==0:
                k=w>>6&31;self.r[rd]=(b<<k)&0xFFFFFFFF if isinstance(b,int)else('SLL',k,b)
            elif fn==27:self.hi=('REM_U32',a,b);self.lo=('DIV_U32',a,b)
            elif fn==16:self.r[rd]=self.hi
            else:raise AssertionError(hex(w))
        elif op==17:
            fs=w>>11&31;fd=w>>6&31
            if rs==4:self.f[fs]=b
            elif rs==0:self.r[rt]=self.f[fs]
            elif rs==16 and fn==50:self.condition=('EQ_S',tuple(sorted((self.f[fs],self.f[rt]),key=repr)))
            elif rs==16 and fn==13:self.f[fd]=('TRUNC_W_S',self.f[fs])
            else:raise AssertionError(hex(w))
        else:raise AssertionError(hex(w))
        self.r[0]=0
    def call(self,target):
        count={0x150ADA20:0,0x15156D24:2,0x151602C0:11}[target]
        args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4,False)for i in range(count))
        packet=()
        if target==0x151602C0:
            packet=(tuple(self.get(add(args[0],i),1,False)for i in range(6)),
                    tuple(self.get(add(args[1],4*i),4,False)for i in range(3)))
        self.events.append(('CALL',target,args,packet));self.calls+=1;self.epoch+=1;self.public={}
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=('CLOBBER',self.calls,i)
        self.f[:20]=[('CLOBBER_F',self.calls,i)for i in range(20)]
        self.hi=self.lo=('CLOBBER_HILO',self.calls)
        self.r[2]=('RNG',self.calls)if target==0x150ADA20 else('RETURN',self.calls)
        for i in range(4):self.put(add(self.r[29],4*i),('HOME',self.calls,i),4,False)
    def run(self):
        while self.pc<len(self.words):
            i=self.pc;w=self.words[i];op=w>>26;rs=w>>21&31;rt=w>>16&31
            if op==3:
                self.instruction(self.words[i+1]);self.call(((w&0x3FFFFFF)<<2)|0x10000000);self.pc=i+2
            elif op==0 and w&63==8:
                self.instruction(self.words[i+1]);assert self.r[rs]==self.initial[31]
                assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30))
                return ('RETURN',tuple(self.path),tuple(self.events))
            elif op==0 and w&63==13:return ('BREAK',tuple(self.path),tuple(self.events))
            elif op in(1,5)or(op==17 and rs==8):
                pred=('GE_ZERO_S32',self.r[rs])if op==1 else('NE',self.r[rs],self.r[rt])if op==5 else self.condition
                taken=next(self.choices);self.path.append((pred,taken))
                likely=op==1 and rt in(2,3)
                if taken or not likely:self.instruction(self.words[i+1])
                self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
            else:self.instruction(w);self.pc=i+1
        raise AssertionError('No return')

def compare(raw,truth):
    paths={}
    for choices in itertools.product((False,True),repeat=5):
        a=Symbolic(raw,choices).run();b=Symbolic(truth,choices).run()
        assert a==b,('Symbolic mismatch',choices,a,b)
        paths[repr(a[1])]=a
    assert len(paths)==9,len(paths)
    return len(paths)

def main():
    target_packet.prepare()
    obj=r.O/'replay-original-target.o'
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(r.O/'original-func_15156B54.s')],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);assert rr==orr
    raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms))
    assert struct.pack('>116I',*truth)==(r.O/('original-'+r.FN+'.bin')).read_bytes()
    assert len(raw)==len(truth)==116
    paths=compare(raw,truth);controls=[]
    for label,i,w in(('wrong-opaque-header-byte',93,0x27A40076),('wrong-coordinate-field',65,0xC4800004),
                      ('wrong-final-range-field',102,0x84690002),('wrong-RNG-modulus',58,0x2401000C),
                      ('wrong-point-spill-reload',60,0x8FA4004C)):
        bad=list(raw);bad[i]=w
        try:compare(bad,truth)
        except(AssertionError,KeyError,TypeError):controls.append(label)
        else:raise AssertionError(('Ineffective control',label))
    fields=next(csv.reader(io.StringIO((r.B/'conker/retail_word_patches.us.csv').read_text())));rows=[]
    for i,(a,b)in enumerate(zip(raw,truth)):
        if a==b:continue
        assert i*4 not in rr and i*4 not in orr
        rows.append(dict(filename='generated_183640',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations='-',replacement_relocations='-',
            note='Restore proved timed-point effect private stack layout, FP/integer register roles and independent schedule',insert_after='',insert_after_relocations='',omit='false'))
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\n').writerows(rows)
    (r.O/'replay-proposed-guards.csv').write_bytes((r.B/'conker/retail_word_patches.us.csv').read_bytes()+stream.getvalue().encode())
    report=dict(function=r.FN,paths=paths,symbolic_initial_GPRs_public_bytes_RNG_and_FP_bits=True,
        calls_public_accesses_writes_payload_bytes_and_preserved_registers_equal=True,
        exact_header_and_position_addresses_relative_entry_SP=[-20,-32],opaque_sixth_header_byte=-15,
        raw_frame=136,retail_frame=112,private_stack_layout_normalized=True,changed_words=len(rows),
        direct_words=116-len(rows),insertions=0,omissions=0,bindings_identical=True,
        effective_controls=controls,scope=__doc__,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-guard-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
    return report
