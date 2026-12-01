"""All-path ordinary-object proof and induction over the display-list loop.

Independent symbols for ordered public reads overapproximate aliasing. Every
later provider may observe/rewrite all escaped private bytes, not just its own
outputs. The loop step is proved with an arbitrary counter/offset and cursor;
its entry predicate and suffix are compared on every acyclic branch path.
Scope: ordinary valid objects, o32 helpers, nontrapping execution; no MMIO,
asynchronous observer or fault-prefix claim. Native shifts use valid views0..3.
"""
import csv,io,itertools,json,struct,subprocess
from tools.experiments import game_registered_model_renderer_15157420_compile as r
from tools.experiments import game_registered_model_renderer_15157420_packet as target_packet
from tools.experiments.game_tapered_triangle_renderer_151564f8_block import Renderer
from tools.experiments.game_timed_point_effect_15156b54_block import add,s32,mask,signed,eq
FLAGS,ENV_COLOR,PRIM_COLOR,PRIM,ENV,MATERIAL,TEXTURE,LIGHT=0x15142B7C,0x151441A4,0x151442FC,0x15142C10,0x15142CF0,0x1513F4E4,0x15142FBC,0x151462C8
def bit_or(a,b):
    terms=[];constant=0
    for v in(a,b):
        for x in(v[1]if isinstance(v,tuple)and v[0]=='OR32'else(v,)):
            if isinstance(x,int):constant|=x
            else:terms.append(x)
    terms=sorted(set(terms),key=repr)
    if constant:terms.append(constant)
    return 0 if not terms else terms[0]if len(terms)==1 else('OR32',tuple(terms))
def low5(v):
    if isinstance(v,int):return v&31
    if isinstance(v,tuple)and v[0]in('SIGNED','LOW')and v[1]>=5:return low5(v[2])
    return('LOW5',v)
def bit_and(a,b):
    if isinstance(a,int)and isinstance(b,int):return a&b
    return('AND32',tuple(sorted((a,b),key=repr)))
class ModelRenderer(Renderer):
    def __init__(self,words,choices):
        super().__init__(words,choices)
        self.r[4]=('GDL',);self.r[5]=('OWNER',);self.r[6]=('VIEW',);self.initial=self.r[:];self.initial_f=self.f[:]
        self.loop_summary=False
    def instruction(self,w):
        op,rs,rt,rd,sh,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        a,b=self.r[rs],self.r[rt];imm=((w&65535)^32768)-32768
        if op==32:self.r[rt]=signed(self.get(add(a,imm),1),8)
        elif op==10:self.r[rt]=('LT_S32',a,imm)
        elif op==12:self.r[rt]=bit_and(a,w&65535)
        elif op==13:self.r[rt]=bit_or(a,w&65535)
        elif op==0 and fn==37:self.r[rd]=bit_or(a,b)
        elif op==0 and fn==36:self.r[rd]=bit_and(a,b)
        elif op==0 and fn==4:self.r[rd]=('SLLV32',b,low5(a))
        elif op==0 and fn==42:self.r[rd]=('LT_S32',a,b)
        else:super().instruction(w)
        self.r[0]=0
    def call(self,target,role=None):
        count={'pre':5,'post':4}.get(role)if role else{FLAGS:3,ENV_COLOR:14,PRIM_COLOR:14,PRIM:6,ENV:8,MATERIAL:3,TEXTURE:4,LIGHT:9}[target]
        args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4,False)for i in range(count))
        if role=='pre':self.escaped.update({args[3]:1,args[4]:1})
        if role=='post':self.escaped[args[3]]=1
        if target in(ENV_COLOR,PRIM_COLOR):self.escaped.update({v:2 for v in args[:4]})
        if target in(PRIM,ENV,MATERIAL,TEXTURE):self.escaped[args[-1]]=1
        observation=tuple((p,n,self.get(p,n,False))for p,n in sorted(self.escaped.items(),key=repr))
        self.events.append(('CALL',role or target,target,args,observation));self.calls+=1
        for p,n in self.escaped.items():self.put(p,('ESCAPED',self.calls,p),n,False)
        self.epoch+=1
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=('CLOBBER',self.calls,i)
        self.f[:20]=[('CLOBBER_F',self.calls,i)for i in range(20)];self.hi=self.lo=('CLOBBER_HILO',self.calls)
        self.r[2]=('RETURN',self.calls)
        for i in range(4):self.put(add(self.r[29],4*i),('HOME',self.calls,i),4,False)
    def pred(self,w):
        op,rs,rt=w>>26,w>>21&31,w>>16&31
        if op in(4,20):return eq(self.r[rs],self.r[rt])
        if op in(5,21):return('NE',eq(self.r[rs],self.r[rt])[1])
        if op==6:return('LE_ZERO_S32',self.r[rs])
        raise AssertionError(('Branch',hex(w)))
    def summarize_loop(self):
        assert self.pc==239 and self.r[3]==self.r[4]==0 and self.r[5]==0xDE000000
        self.instruction(self.words[241])
        assert self.r[2]==self.r[17] and self.r[7]==('S',-5)
        self.events.append(('INDUCTIVE_DISPLAY_LIST_LOOP',self.r[17],self.r[16],self.r[7]))
        self.r[17]=('LOOP_END_CURSOR',self.r[17]);self.r[2]=('LOOP_UNUSED',2);self.r[3]=('LOOP_UNUSED',3);self.r[4]=('LOOP_UNUSED',4)
        self.epoch+=1;self.pc=254;self.loop_summary=True
    def run(self):
        while self.pc<len(self.words):
            i=self.pc;w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op==3:
                self.r[31]=('LINK',i+2)
                self.instruction(self.words[i+1]);self.call(0x10000000|((w&0x3FFFFFF)<<2));self.pc=i+2
            elif op==0 and w&63==9:
                target=self.r[rs];role='pre'if i==21 else'post';assert i in(21,263)
                assert w>>11&31==31;self.r[31]=('LINK',i+2)
                self.instruction(self.words[i+1]);self.call(target,role);self.pc=i+2
            elif op==0 and w&63==8:
                self.instruction(self.words[i+1]);assert self.r[rs]==self.initial[31]
                assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30))and self.f[20:]==self.initial_f[20:]
                return tuple(self.path),tuple(self.events),self.r[2]
            elif op==4 and rs==rt:
                self.instruction(self.words[i+1]);self.pc=i+1+(((w&65535)^32768)-32768)
            elif op in(4,5,6,20,21):
                pred=self.pred(w);taken=next(self.choices);self.path.append((pred,taken))
                if taken or op not in(20,21):self.instruction(self.words[i+1])
                if i==239 and not taken:self.summarize_loop()
                else:self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
            else:self.instruction(w);self.pc=i+1
        raise AssertionError('No return')
def loop_step(words,taken):
    m=ModelRenderer(words,());m.r[29]=('S',-136);m.r[16]=('OWNER',);m.r[17]=m.r[2]=('ITER_CURSOR',)
    m.r[3]=('ITERATION',);m.r[4]=('ITERATION_BYTE_OFFSET',);m.r[5]=0xDE000000;m.r[7]=('S',-5)
    initial=m.r[:]
    for i in range(242,252):m.instruction(words[i])
    assert words[252]>>26==21 and ((words[252]&65535)^32768)-32768==-11
    pred=m.pred(words[252])
    if taken:m.instruction(words[253])
    assert m.r[17]==add(initial[17],8)and m.r[3]==add(initial[3],1)and m.r[4]==add(initial[4],4)
    assert all(m.r[i]==initial[i]for i in(16,*range(18,24),28,29,30,31,5,7))and m.f==m.initial_f
    return tuple(m.events),pred,m.r[17],m.r[3],m.r[4],m.r[5],m.r[7],m.r[2]
def compare(raw,truth):
    assert len(raw)==len(truth)==272
    for taken in(False,True):assert loop_step(raw,taken)==loop_step(truth,taken),('Loop induction',taken)
    paths=set()
    for choices in itertools.product((False,True),repeat=12):
        a=ModelRenderer(raw,choices).run();b=ModelRenderer(truth,choices).run()
        for label,left,right in zip(('branches','public/calls','return'),a,b):
            if left!=right:
                at=next((i for i,(x,y)in enumerate(zip(left,right))if x!=y),min(len(left),len(right)))if isinstance(left,tuple)else 0
                raise AssertionError((label,choices,at,repr(left[at:at+1])[:2000],repr(right[at:at+1])[:2000]))
        paths.add(repr(a[0]))
    return len(paths)
def main():
    target_packet.prepare()
    obj=r.O/'replay-original-target.o'
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(r.O/'original-func_15157420.s')],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN)
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms));assert struct.pack('>272I',*truth)==(r.O/'original-func_15157420.bin').read_bytes()
    paths=compare(raw,truth);controls=[]
    for label,index,value in(('wrong-escaped-accepted-address',18,truth[18]^1),('wrong-escaped-sync-address',22,truth[22]^1),
                              ('wrong-color-source-byte',49,truth[49]^1),('wrong-list-base',243,truth[243]^4),
                              ('wrong-loop-cursor-growth',244,truth[244]^4),('wrong-state-helper-binding',47,0x0D44FD39)):
        bad=list(truth);bad[index]=value
        try:compare(tuple(bad),truth)
        except(AssertionError,KeyError,TypeError):controls.append(label)
        else:raise AssertionError(('Ineffective proof control',label))
    pair=[i for i,w in enumerate(truth[:-1])if w>>26==35 and w>>21&31==3 and w&65535==4 and truth[i+1]>>26==35 and truth[i+1]>>21&31==3 and truth[i+1]&65535==0]
    assert len(pair)==1;bad=list(truth);i=pair[0];bad[i],bad[i+1]=bad[i+1],bad[i]
    try:compare(tuple(bad),truth)
    except(AssertionError,KeyError,TypeError):controls.append('reordered-texture-pair-reads')
    else:raise AssertionError('Ineffective read-order control')
    fields=next(csv.reader(io.StringIO((r.B/'conker/retail_word_patches.us.csv').read_text())));rows=[]
    encode=lambda refs:'|'.join(kind+':'+name for kind,name in refs)if refs else'-'
    for i,(a,b)in enumerate(zip(struct.unpack('>272I',rb),struct.unpack('>272I',ob))):
        if a==b and rr.get(i*4,[])==orr.get(i*4,[]):continue
        rows.append(dict(filename='generated_183640',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',
            expected_relocations=encode(rr.get(i*4,[])),replacement_relocations=encode(orr.get(i*4,[])),
            note='Restore proved registered model renderer register roles and independent schedule',insert_after='',insert_after_relocations='',omit='false'))
    out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows)
    (r.O/'replay-proposed-guards.csv').write_bytes((r.B/'conker/retail_word_patches.us.csv').read_bytes()+out.getvalue().encode())
    report=dict(function=r.FN,paths=paths,loop_arbitrary_counter_offset_and_cursor_step_induction=True,
        raw_words=272,retail_words=272,raw_frame=136,retail_frame=136,
        ordered_public_reads_writes_calls_branch_predicates_and_return_equal=True,
        all_later_providers_observe_and_may_rewrite_all_escaped_private_outputs=True,
        exact_escaped_private_addresses=True,preserved_GPRs_and_FPRs=True,link_register_lifetime_modeled=True,
        guard_rows=len(rows),changed_words=sum(a!=b for a,b in zip(raw,truth)),direct_words=sum(a==b for a,b in zip(raw,truth)),
        insertions=0,omissions=0,raw_relocation_sites=len(rr),original_relocation_sites=len(orr),effective_controls=controls,
        source_installed=target_packet.installed(),matching_credit=0,scope=__doc__)
    (r.O/'replay-guard-proof.json').write_text(json.dumps(report,indent=2)+'\n')
    (r.O/'replay-symbolic-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
    return report
