"""All-path ordinary-object proof, with explicit redundant-move and dead-tail accounting."""
import csv,io,itertools,json,struct,subprocess
from tools.experiments import game_timed_packet_renderer_1515bbf0_compile as r
from tools.experiments import game_timed_packet_renderer_1515bbf0_packet as target_packet
from tools.experiments.game_registered_model_renderer_15157420_block import ModelRenderer
from tools.experiments.game_timed_point_effect_15156b54_block import add
FLAGS,ECOLOR,PCOLOR,PRIM,ENV,UPLOAD,MATERIAL,TEXTURE=0x15142B7C,0x151441A4,0x151442FC,0x15142C10,0x15142CF0,0x15142E24,0x1513F4E4,0x15142FBC
class PacketRenderer(ModelRenderer):
    def call(self,target,role=None):
        count={FLAGS:3,ECOLOR:14,PCOLOR:14,PRIM:6,ENV:8,UPLOAD:11,MATERIAL:3,TEXTURE:4}[target]
        args=tuple(self.r[4+i]if i<4 else self.get(add(self.r[29],4*i),4,False)for i in range(count))
        if target in(ECOLOR,PCOLOR):self.escaped.update({v:2 for v in args[:4]})
        if target in(PRIM,ENV,MATERIAL,TEXTURE,UPLOAD):self.escaped[args[9]if target==UPLOAD else args[-1]]=1
        observed=tuple((p,n,self.get(p,n,False))for p,n in sorted(self.escaped.items(),key=repr))
        self.events.append(('CALL',target,args,observed));self.calls+=1
        for p,n in self.escaped.items():self.put(p,('ESCAPED',self.calls,p),n,False)
        self.epoch+=1
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=('CLOBBER',self.calls,reg)
        self.f[:20]=[('CLOBBER_F',self.calls,i)for i in range(20)];self.hi=self.lo=('CLOBBER_HILO',self.calls)
        self.r[2]=('RETURN',self.calls)
        for i in range(4):self.put(add(self.r[29],4*i),('HOME',self.calls,i),4,False)
    def run(self):
        while self.pc<len(self.words):
            i=self.pc;w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op==3:
                self.r[31]=('LINK',i+2);self.instruction(self.words[i+1]);self.call(0x10000000|((w&0x3FFFFFF)<<2));self.pc=i+2
            elif op==0 and w&63==8:
                self.instruction(self.words[i+1]);assert self.r[rs]==self.initial[31]
                assert all(self.r[j]==self.initial[j]for j in(*range(16,24),28,29,30))and self.f[20:]==self.initial_f[20:]
                return tuple(self.path),tuple(self.events),self.r[2]
            elif op==4 and rs==rt:
                self.instruction(self.words[i+1]);self.pc=i+1+(((w&65535)^32768)-32768)
            elif op in(4,5,6,20,21):
                pred=self.pred(w);taken=next(self.choices);self.path.append((pred,taken))
                if taken or op not in(20,21):self.instruction(self.words[i+1])
                self.pc=i+1+(((w&65535)^32768)-32768)if taken else i+2
            else:self.instruction(w);self.pc=i+1
        raise AssertionError('No return')
def compare(raw,truth):
    paths=set()
    for choices in itertools.product((False,True),repeat=1):
        a=PacketRenderer(raw,choices).run();b=PacketRenderer(truth,choices).run()
        for label,left,right in zip(('branches','ordered public accesses and escaped observations','return'),a,b):
            if left!=right:
                at=next((i for i,(x,y)in enumerate(zip(left,right))if x!=y),min(len(left),len(right)))if isinstance(left,tuple)else 0
                raise AssertionError((label,choices,at,repr(left[at:at+1])[:2000],repr(right[at:at+1])[:2000]))
        paths.add(repr(a[0]))
    return len(paths)
def main():
    target_packet.prepare()
    obj=r.O/'replay-original-target.o';q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(r.O/('original-'+r.FN+'.s'))],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(obj,r.FN)
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms))
    assert len(raw)==151 and len(truth)==152 and struct.pack('>152I',*truth)==(r.O/('original-'+r.FN+'.bin')).read_bytes()
    assert raw[128]==0x01202825 and raw[-1]==0 and truth[-2:]==(0x03E00008,0)
    paths=compare(raw,truth);controls=[]
    for label,index in(('wrong-sync',7),('wrong-color-byte',8),('wrong-texture-source',90),('wrong-vertex-address',133),('wrong-triangle',137)):
        bad=list(truth);bad[index]^=1
        try:compare(bad,truth)
        except(AssertionError,KeyError,TypeError):controls.append(label)
        else:raise AssertionError(('Ineffective proof control',label))
    bad=list(truth);bad[125],bad[126]=bad[126],bad[125]
    try:compare(bad,truth)
    except(AssertionError,KeyError,TypeError):controls.append('reordered-mode-pair-reads')
    else:raise AssertionError('Ineffective ordered-read control')
    fields=next(csv.reader(io.StringIO((r.B/'conker/retail_word_patches.us.csv').read_text())));rows=[]
    encode=lambda refs:'|'.join(k+':'+n for k,n in refs)if refs else'-'
    rw=struct.unpack('>151I',rb);ow=struct.unpack('>152I',ob)
    for i,a in enumerate(rw):
        at=i*4;j=i if i<128 else i-1;b=ow[j]if i!=128 else a
        before=rr.get(at,[]);after=orr.get(j*4,[])if i!=128 else before
        if a==b and before==after and i not in(128,150):continue
        rows.append(dict(filename='generated_188F90',function=r.FN,offset=hex(at),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',
            expected_relocations=encode(before),replacement_relocations=encode(after),note='Restore proved packet renderer register/schedule roles; omit redundant argument move and retain unreachable retail return',
            insert_after='0x03E00008'if i==150 else'',insert_after_relocations='-'if i==150 else'',omit='true'if i==128 else'false'))
    stream=io.StringIO(newline='');csv.DictWriter(stream,fieldnames=fields,lineterminator='\n').writerows(rows)
    (r.O/'replay-proposed-guards.csv').write_bytes((r.B/'conker/retail_word_patches.us.csv').read_bytes()+stream.getvalue().encode())
    aligned=list(raw[:128])+list(raw[129:]);assert len(aligned)==150
    q=dict(function=r.FN,normalization_proved=True,paths=paths,raw_words=151,retail_reachable_words=150,retail_slot_words=152,frame=120,
        guard_rows=len(rows),insertions=1,inserted_unreachable_return_words=1,omissions=1,omitted_redundant_argument_move_word=128,
        direct_aligned_words=sum(a==b for a,b in zip(aligned,truth)),all_ordered_public_reads_writes_calls_returns_equal=True,
        all_later_helpers_may_observe_and_rewrite_escaped_objects=True,exact_physical_stack_addresses=True,preserved_GPRs_FPRs_RA=True,
        tail_original_words_retained=True,tail_not_invented_as_C_operation=True,target_relocation_sites=len(rr),original_relocation_sites=len(orr),
        effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,scope='Ordinary valid objects and o32 helpers. Fresh symbolic value per public read; no MMIO, asynchronous observer or fault-prefix claim. Tail is preserved without asserting original source ownership.')
    for n in('replay-guard-proof.json','symbolic-screen.json'):(r.O/n).write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps(q),flush=True);return q
