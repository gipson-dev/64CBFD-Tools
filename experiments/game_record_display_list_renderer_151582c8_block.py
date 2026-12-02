"""All-path proof of independent scheduling and caller-saved GPR allocation.

Every ordered public read is a fresh symbolic value. Every helper can observe
and rewrite all previously escaped stack objects and clobber o32 volatile
registers. Escaped physical addresses, branches, call arguments, ordered public
accesses and returned cursor must agree. Ordinary valid object scope only;
no asynchronous observers, MMIO or fault-prefix claim.
"""
import csv,io,itertools,json,struct,subprocess
from tools.experiments import game_record_display_list_renderer_151582c8_compile as r
from tools.experiments import game_record_display_list_renderer_151582c8_packet as target_packet
from tools.experiments.game_registered_model_renderer_15157420_block import ModelRenderer

class RecordRenderer(ModelRenderer):
    def call(self,target,role=None):
        if role=='matrix':
            args=tuple(self.r[4:6]);self.events.append(('CALL','matrix',target,args,()))
            self.calls+=1;self.epoch+=1
            for i in(1,2,3,*range(4,16),24,25):self.r[i]=('CLOBBER',self.calls,i)
            self.f[:20]=[('CLOBBER_F',self.calls,i)for i in range(20)]
            self.hi=self.lo=('CLOBBER_HILO',self.calls);self.r[2]=('RETURN',self.calls)
            for i in range(4):self.put(('S',self.r[29][1]+4*i),('HOME',self.calls,i),4,False)
        else:super().call(target)
    def run(self):
        while self.pc<len(self.words):
            i=self.pc;w=self.words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op==3:
                self.r[31]=('LINK',i+2);self.instruction(self.words[i+1])
                self.call(0x10000000|((w&0x3FFFFFF)<<2));self.pc=i+2
            elif op==0 and w&63==9:
                assert i==21 and w>>11&31==31
                target=self.r[rs];self.r[31]=('LINK',i+2)
                self.instruction(self.words[i+1]);self.call(target,'matrix');self.pc=i+2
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
    assert len(raw)==len(truth)==177
    paths=set()
    for choices in itertools.product((False,True),repeat=4):
        a=RecordRenderer(raw,choices).run();b=RecordRenderer(truth,choices).run()
        for label,left,right in zip(('branch predicates','ordered accesses and calls','return'),a,b):
            if left!=right:
                at=next((i for i,(x,y)in enumerate(zip(left,right))if x!=y),min(len(left),len(right)))if isinstance(left,tuple)else 0
                raise AssertionError((label,choices,at,repr(left[at:at+1])[:1800],repr(right[at:at+1])[:1800]))
        paths.add(repr(a[0]))
    return len(paths)

def main():
    target_packet.prepare()
    original=r.O/'replay-original-target.o'
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(original),str(r.O/('original-'+r.FN+'.s'))],cwd=r.R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(original,r.FN)
    assert rr==orr
    syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    raw=tuple(r.bound_blob(rb,rr,syms));truth=tuple(r.bound_blob(ob,orr,syms))
    assert struct.pack('>177I',*truth)==(r.O/('original-'+r.FN+'.bin')).read_bytes()
    paths=compare(raw,truth);controls=[]
    for label,index,word in(('wrong-sync-address',8,truth[8]^1),('wrong-color-input',32,truth[32]^1),
        ('wrong-callback-return-gate',23,truth[23]^0x04000000),('wrong-mode-low-half',141,truth[141]^2),
        ('wrong-matrix-buffer-shift',158,truth[158]^0x40),('wrong-display-list-call',162,truth[162]^0x10000)):
        bad=list(truth);bad[index]=word
        try:compare(bad,truth)
        except(AssertionError,KeyError,TypeError):controls.append(label)
        else:raise AssertionError(('Ineffective control',label))
    bad=list(truth);bad[117],bad[118]=bad[118],bad[117]
    try:compare(bad,truth)
    except(AssertionError,KeyError,TypeError):controls.append('reordered-table-pair-reads')
    else:raise AssertionError('Ineffective ordered-read control')
    fields=next(csv.reader(io.StringIO((r.B/'conker/retail_word_patches.us.csv').read_text())));rows=[]
    encode=lambda refs:'|'.join(k+':'+n for k,n in refs)if refs else'-'
    for i,(a,b)in enumerate(zip(struct.unpack('>177I',rb),struct.unpack('>177I',ob))):
        if a==b and rr.get(i*4,[])==orr.get(i*4,[]):continue
        rows.append(dict(filename='generated_185560',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',
            expected_relocations=encode(rr.get(i*4,[])),replacement_relocations=encode(orr.get(i*4,[])),
            note='Restore proved record renderer caller-saved GPR allocation and independent constant schedule',insert_after='',insert_after_relocations='',omit='false'))
    out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(rows)
    (r.O/'replay-proposed-guards.csv').write_bytes((r.B/'conker/retail_word_patches.us.csv').read_bytes()+out.getvalue().encode())
    report=dict(function=r.FN,normalization_proved=True,paths=paths,raw_words=177,retail_words=177,frame=112,
        direct_words=sum(a==b for a,b in zip(raw,truth)),guard_rows=len(rows),insertions=0,omissions=0,
        ordered_public_reads_writes_calls_branches_returns_equal=True,exact_escaped_stack_addresses=True,
        all_later_helpers_may_rewrite_escaped_outputs=True,preserved_GPRs_FPRs_and_RA=True,
        same_symbolic_relocations=True,relocation_sites=len(rr),effective_controls=controls,
        source_installed=target_packet.installed(),matching_credit=0,scope=__doc__)
    for name in('replay-guard-proof.json','symbolic-screen.json'):(r.O/name).write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True);return report
