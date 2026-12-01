"""All-path ordinary-object proof; no public disjointness assumption.

Each ordered public read is an independent symbolic value. Allocator and bzero
may mutate public storage and all caller-saved state. Only unescaped private
spills/temporaries may differ. Compare ordered public reads/writes/calls, branch
predicates, all FP operations/operands, return, and saved GPR/FPR preservation.
Scope: valid objects, o32 helper ABI, nontrapping FP; no async/MMIO/fault-prefix.
"""
import csv,io,itertools,json,struct,subprocess
from tools.experiments import game_tapered_resource_constructor_15156190_compile as r
from tools.experiments import game_tapered_resource_constructor_15156190_packet as target_packet
from tools.experiments.game_tapered_triangle_renderer_151564f8_block import Renderer
from tools.experiments.game_timed_point_effect_15156b54_block import add,eq
ALLOC,ZERO=0x15167A68,0x100226F0
class Constructor(Renderer):
    def __init__(self,words,choices):
        super().__init__(words,choices)
        self.r[4]=('INPUT',);self.r[5]=('KIND',);self.r[6]=('EXTRA',);self.r[7]=('SLOT',)
        self.initial=self.r[:];self.initial_f=self.f[:]
    def call(self,target):
        count={ALLOC:6,ZERO:2}[target]
        args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4,False)for i in range(count))
        assert all(not(isinstance(v,tuple)and v[0]=='S')for v in args),('Escaped private local',args)
        self.events.append(('CALL',target,args));self.calls+=1;self.epoch+=1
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
                assert self.f[20:]==self.initial_f[20:]
                return tuple(self.path),tuple(self.events),tuple(self.fp_events),self.r[2]
            elif op==4 and rs==rt:
                self.instruction(self.words[i+1]);self.pc=i+1+(((w&65535)^32768)-32768)
            elif op in(4,5):
                pred=(('EQ'if op==4 else'NE'),eq(self.r[rs],self.r[rt])[1])
                taken=next(self.choices);self.path.append((pred,taken));self.instruction(self.words[i+1])
                self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
            else:self.instruction(w);self.pc=i+1
        raise AssertionError('No return')
def compare(raw,truth):
    paths=set()
    for choices in itertools.product((False,True),repeat=3):
        a=Constructor(raw,choices).run();b=Constructor(truth,choices).run()
        for label,left,right in zip(('branches','public/calls','FP stream','return'),a,b):
            if left!=right:
                at=next((i for i,(x,y)in enumerate(zip(left,right))if x!=y),min(len(left),len(right)))if isinstance(left,tuple)else 0
                raise AssertionError((label,choices,at,repr(left[at:at+1])[:1800],repr(right[at:at+1])[:1800]))
        paths.add(repr(a[0]))
    assert len(paths)==6,len(paths)
    return len(paths)
def main():
    target_packet.prepare()
    obj=r.O/'replay-original-target.o'
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(r.O/'original-func_15156190.s')],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN);assert rr==orr and len(rr)==2
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms))
    assert struct.pack('>126I',*truth)==(r.O/'original-func_15156190.bin').read_bytes()
    paths=compare(raw,truth);controls=[]
    for label,index,word in(('wrong-vertex-color',31,truth[31]^1),('wrong-direction',80,truth[80]^4),
                           ('wrong-cache-size',33,0x2405000F),('wrong-fade-field',116,truth[116]^2),
                           ('wrong-return-home',120,truth[120]^4),('callee-saved-F20-write',125,0x4480A000)):
        bad=list(truth);bad[index]=word
        try:compare(tuple(bad),truth)
        except(AssertionError,KeyError,TypeError):controls.append(label)
        else:raise AssertionError(('Ineffective control',label,index))
    fields=next(csv.reader(io.StringIO((r.B/'conker/retail_word_patches.us.csv').read_text())));rows=[]
    for i,(a,b)in enumerate(zip(struct.unpack('>126I',rb),struct.unpack('>126I',ob))):
        if a==b:continue
        assert i*4 not in rr and i*4 not in orr
        rows.append(dict(filename='generated_183640',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations='-',replacement_relocations='-',
                         note='Restore proved tapered-resource constructor temporary registers, private spill and independent schedule',insert_after='',insert_after_relocations='',omit='false'))
    out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows)
    (r.O/'replay-proposed-guards.csv').write_bytes((r.B/'conker/retail_word_patches.us.csv').read_bytes()+out.getvalue().encode())
    report=dict(function=r.FN,paths=paths,ordered_public_reads_writes_calls_branch_predicates_FP_operations_and_return_equal=True,
        arbitrary_initial_GPRs_FPRs_stack_and_ordered_public_read_values=True,no_public_nonaliasing_assumption=True,
        preserved_GPRs_and_F20_through_F31_checked_each_return=True,no_escaped_private_locals=True,
        raw_words=126,retail_words=126,raw_frame=72,retail_frame=72,changed_words=len(rows),direct_words=126-len(rows),guard_rows=len(rows),
        insertions=0,omissions=0,bindings_identical=True,relocation_sites=2,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,scope=__doc__)
    (r.O/'replay-guard-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
    return report
