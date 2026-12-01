"""Whole-routine symbolic proof with fresh values for every ordered public read.

Public reads are independent overapproximations, so proof does not assume
different public addresses are disjoint. Escaped fresh/cursor/sync addresses
must match physically. Helpers may change public memory and volatile state;
unescaped private spill locations may differ. FP nodes preserve operand order
and the ordered FP operation/condition stream, including sqrt/div/truncation.
Scope: ordinary valid object storage, helper ABI and nontrapping FP; no
asynchronous observer, MMIO or enabled-trap/fault-prefix claim.
"""
import csv,io,itertools,json,struct,subprocess
from tools.experiments import game_tapered_triangle_renderer_151564f8_compile as r
from tools.experiments import game_tapered_triangle_renderer_151564f8_packet as target_packet
from tools.experiments.game_timed_point_effect_15156b54_block import Symbolic,add,s32,mask,byte,combine,signed,eq
ALLOC,COPY,FLAGS,PRIM,ENV,MATERIAL,TEXTURE=0x151D5D60,0x10022EC0,0x15142B7C,0x15142C10,0x15142CF0,0x1513F4E4,0x15142FBC

def integer_or(a,b):
    if isinstance(a,int)and isinstance(b,int):return a|b
    if a==0:return b
    if b==0:return a
    return('OR',tuple(sorted((a,b),key=repr)))

class Renderer(Symbolic):
    def __init__(self,words,choices):
        super().__init__(words,choices)
        self.r[4]=('GDL',);self.r[5]=('OWNER',);self.r[6]=('VIEW',);self.initial=self.r[:]
        self.reads=0;self.fp_events=[];self.escaped={}
    def get(self,p,n,record=True):
        if isinstance(p,tuple)and p[0]=='S':return super().get(p,n,record)
        assert record,'Every public read must be observed'
        value=('READ',self.reads,self.epoch,p,n);self.reads+=1
        self.events.append(('R',p,n,value));return value
    def instruction(self,w):
        op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        a,b=self.r[rs],self.r[rt];imm=((w&65535)^32768)-32768
        if op==12:self.r[rt]=a&(w&65535)if isinstance(a,int)else('AND',a,w&65535)
        elif op==13:self.r[rt]=integer_or(a,w&65535)
        elif op==37:self.r[rt]=self.get(add(a,imm),2)
        elif op==57:self.put(add(a,imm),self.f[rt],4)
        elif op==0 and fn==37:self.r[rd]=integer_or(a,b)
        elif op==0 and fn in(2,3):
            self.r[rd]=((s32(b)if fn==3 else b)>>sh)&0xFFFFFFFF if isinstance(b,int)else('SRA'if fn==3 else'SRL',sh,b)
        elif op==17 and rs==16:
            fs,fd=rd,sh;x,y=self.f[fs],self.f[rt]
            if fn in(0,1,2,3,4):
                node=('FP',fn,x)if fn==4 else('FP',fn,x,y)
                self.fp_events.append(node);self.f[fd]=node
            elif fn==6:self.f[fd]=x
            elif fn==13:
                node=('TRUNC_W_S',x);self.fp_events.append(node);self.f[fd]=node
            elif fn==50:
                node=('EQ_S',x,y);self.fp_events.append(node);self.condition=node
            else:raise AssertionError(('FP instruction',hex(w)))
        else:super().instruction(w)
        self.r[0]=0
    def call(self,target):
        count={ALLOC:5,COPY:3,FLAGS:3,PRIM:6,ENV:8,MATERIAL:3,TEXTURE:4}[target]
        args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4,False)for i in range(count))
        sync=args[-1]if target in(PRIM,ENV,MATERIAL,TEXTURE)else None
        if target==ALLOC:self.escaped.update({args[3]:4,args[4]:1})
        if sync is not None:self.escaped[sync]=1
        observation=tuple((p,n,self.get(p,n,False))for p,n in sorted(self.escaped.items(),key=repr))
        self.events.append(('CALL',target,args,observation));self.calls+=1
        if target==COPY:
            assert args[2]==48
            for i in range(48):self.put(add(args[0],i),self.get(add(args[1],i),1),1)
        # A provider may retain any escaped pointer and change its object again
        # on a later call. These values are independent across calls and fields.
        for p,n in self.escaped.items():self.put(p,('ESCAPED',self.calls,p),n,False)
        self.epoch+=1
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=('CLOBBER',self.calls,i)
        self.f[:20]=[('CLOBBER_F',self.calls,i)for i in range(20)]
        self.hi=self.lo=('CLOBBER_HILO',self.calls)
        self.r[2]=('RETURN',self.calls)
        for i in range(4):self.put(add(self.r[29],4*i),('HOME',self.calls,i),4,False)
    def run(self):
        while self.pc<len(self.words):
            i=self.pc;w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op==3:
                self.instruction(self.words[i+1]);self.call(0x10000000|((w&0x3FFFFFF)<<2));self.pc=i+2
            elif op==0 and w&63==8:
                self.instruction(self.words[i+1]);assert self.r[rs]==self.initial[31]
                assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30))
                return tuple(self.path),tuple(self.events),tuple(self.fp_events),self.r[2]
            elif op in(4,20)and rs==rt:
                self.instruction(self.words[i+1]);self.pc=i+1+(((w&65535)^32768)-32768)
            elif op in(4,20)or op==17 and rs==8:
                pred=eq(self.r[rs],self.r[rt])if op in(4,20)else('BC1',rt,self.condition)
                taken=next(self.choices);self.path.append((pred,taken))
                if taken or op!=20:self.instruction(self.words[i+1])
                self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
            else:self.instruction(w);self.pc=i+1
        raise AssertionError('No return')

def compare(raw,truth):
    paths=set()
    for choices in itertools.product((False,True),repeat=4):
        a=Renderer(raw,choices).run();b=Renderer(truth,choices).run()
        for label,left,right in zip(('branches','public/calls','FP stream','return'),a,b):
            if left!=right:
                if isinstance(left,tuple)and isinstance(right,tuple):
                    at=next((i for i,(x,y)in enumerate(zip(left,right))if x!=y),min(len(left),len(right)))
                    raise AssertionError((label,choices,at,repr(left[at:at+1])[:1400],repr(right[at:at+1])[:1400]))
                raise AssertionError((label,choices))
        paths.add(repr(a[0]))
    assert len(paths)==16
    return len(paths)

def main():
    target_packet.prepare()
    obj=r.O/'replay-original-target.o';q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(r.O/'original-func_151564F8.s')],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);assert rr==orr
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms));assert struct.pack('>256I',*truth)==(r.O/'original-func_151564F8.bin').read_bytes()
    paths=compare(raw,truth);controls=[]
    for label,index,word in(('wrong-escaped-fresh-address',7,truth[7]^1),
        ('wrong-source-coordinate',107,truth[107]^4),
        ('wrong-square-root',167,0x46000006),
        ('wrong-vertex-halfword',216,truth[216]^2)):
        bad=list(truth);bad[index]=word
        try:compare(tuple(bad),truth)
        except(AssertionError,KeyError,TypeError):controls.append(label)
        else:raise AssertionError(('Ineffective proof control',label))
    bad=list(raw);bad[135]^=4
    try:compare(tuple(bad),truth)
    except(AssertionError,KeyError,TypeError):controls.append('wrong-private-spill-home')
    else:raise AssertionError('Ineffective private spill control')
    bad=list(truth);bad[99],bad[100]=bad[100],bad[99]
    try:compare(tuple(bad),truth)
    except(AssertionError,KeyError,TypeError):controls.append('reordered-public-texture-reads')
    else:raise AssertionError('Ineffective ordered-read control')
    fields=next(csv.reader(io.StringIO((r.B/'conker/retail_word_patches.us.csv').read_text())));rows=[]
    rw=struct.unpack('>256I',rb);ow=struct.unpack('>256I',ob)
    encode=lambda refs:'|'.join(kind+':'+name for kind,name in refs)if refs else'-'
    for i,(a,b)in enumerate(zip(rw,ow)):
        if a==b:continue
        rows.append(dict(filename='generated_183640',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',
            expected_relocations=encode(rr.get(i*4,[])),replacement_relocations=encode(orr.get(i*4,[])),
            note='Restore proved tapered-triangle temporary registers, private spills and independent schedule',
            insert_after='',insert_after_relocations='',omit='false'))
    assert len(rows)==108
    out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows)
    (r.O/'replay-proposed-guards.csv').write_bytes((r.B/'conker/retail_word_patches.us.csv').read_bytes()+out.getvalue().encode())
    report=dict(function=r.FN,paths=paths,arbitrary_initial_GPRs_FPRs_stack_and_ordered_public_read_values=True,
        no_public_nonaliasing_assumption=True,exact_escaped_stack_pointer_addresses=True,
        all_escaped_output_objects_observed_and_arbitrarily_rewritten_at_every_later_provider=True,
        ordered_public_reads_writes_calls_branch_predicates_and_return_equal=True,
        ordered_FP_operations_and_operands_equal=True,raw_words=256,retail_words=256,raw_frame=152,retail_frame=152,
        changed_words=len(rows),direct_words=256-len(rows),guard_rows=len(rows),insertions=0,omissions=0,
        bindings_identical=True,relocation_sites=len(rr),effective_controls=controls,
        source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-guard-proof.json').write_text(json.dumps(report,indent=2)+'\n')
    (r.O/'replay-symbolic-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
    return report
