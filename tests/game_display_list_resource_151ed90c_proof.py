"""Compositional bisimulation at all five loop headers, without iteration limits.

Each cut starts with arbitrary public storage, shared private frame/incoming
homes, arbitrary ABI helper effects and symbolic logical loop roles. A segment
ends only at a proved loop relation or at return. This covers both streaming
passes, every allocation/failure and the cleanup loop inductively.
"""
from pathlib import Path
from collections import deque
import json,struct,sys
from tools.experiments import game_display_list_resource_151ed90c_match as p
from tools.tests.game_display_list_resource_151ed90c_normalize import LABEL
from tools.tests.game_record_hud_151ec3e8_terms import PriorMachine,Symbols,NeedChoice,U,S16,S32
CUTS={63:'allocate-lists',69:'scan-commands',84:'cleanup',110:'copy-lists',114:'copy-commands'}
ALLOC=p.SYMBOLS['allocate_memory'];PARSE=p.SYMBOLS['func_1503F62C'];FREE=p.SYMBOLS['func_10004074'];IDENT=p.SYMBOLS['guMtxIdentF'];UPDATE=p.SYMBOLS['func_1503F5B8'];ARITY={ALLOC:4,PARSE:7,FREE:1,IDENT:1,UPDATE:6}
class Machine(PriorMachine):
    def __init__(self,code,s,choices,phase,root,raw):
        super().__init__(code,s,choices,phase);self.raw=raw;self.root=root;self.i=root;self.cut=None;self.private={self.h+j:s.node('PRIVATE-ENTRY',j)for j in range(-64,16,4)}
        for j in range(4):self.r[4+j]=s.node('ARGUMENT',j)
        self.initial_r=self.r[:]
        if root:
            for j in(1,2,3,*range(4,16),24,25):self.r[j]=s.node('DEAD',raw,j)
            self.r[29]=self.h-64
            for j in range(16,22):self.private[self.h-64+36+4*(j-16)]=self.initial_r[j]
            self.private[self.h-4]=self.initial_r[31];self.private[self.h+12]=s.node('ARGUMENT',3)
            R,I,J,B,S,D=(s.node('LOGICAL',name)for name in('owner','index','cleanup-index','bytes','source','destination'));self.r[21]=R;self.r[18]=I;self.r[19]=s.add(0,I,4);self.r[20]=s.add(R,I,4);self.r[17]=223
            if root==69:self.r[16]=B;self.r[3]=S;self.r[5]=1;self.r[7 if raw else 4]=s.node('READ',self.memory,S,4)
            if root==84:self.r[16]=J;self.r[17]=s.add(R,J,4)
            if root in(110,114):
                for reg,value in(({10:0x005041c8,9:0xfffeffff,11:252,8:239}if raw else{8:0x005041c8,7:0xfffeffff,9:252,6:239}).items()):self.r[reg]=value
                if root==114:self.r[3]=S;self.r[4 if raw else 2]=D
    def is_private(self,a):return isinstance(a,int)and self.h-64<=a<self.h+16
    def load(self,a,n=4):
        if self.is_private(a):assert n==4;return self.private[a]
        v=self.s.node('READ',self.memory,a,n);self.trace.append(('READ',a,n,v));return v
    def store(self,a,v,n=4):
        v=self.mask(v,(1<<(8*n))-1)if n!=4 else v
        if self.is_private(a):assert n==4;self.private[a]=v
        else:self.trace.append(('WRITE',a,n,v));self.memory=self.s.node('WRITE',self.memory,a,n,v)
    def execute(self,i):
        w=self.code[i];op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
        if op==0 and fn==2:
            self.visits.add(i);v=self.r[rt];n=w>>6&31;self.r[rd]=v>>n if isinstance(v,int)else self.s.node('SRL',v,n);self.r[0]=0
        elif op==0 and fn==36:
            self.visits.add(i);a,b=self.r[rs],self.r[rt]
            if isinstance(a,int):v=self.mask(b,a)
            elif isinstance(b,int):v=self.mask(a,b)
            else:v=self.s.node('AND-PAIR',*sorted((a,b),key=str))
            self.r[rd]=v;self.r[0]=0
        elif op==0 and fn==42:self.visits.add(i);self.r[rd]=self.bool32(self.lt(self.r[rs],self.r[rt]));self.r[0]=0
        else:super().execute(i)
    def helper(self,t):
        assert t in ARITY;count=ARITY[t];args=tuple(self.r[4:4+min(count,4)])+tuple(self.load(self.r[29]+4*j)for j in range(4,count));sig=(t,args,self.memory,tuple(sorted(self.private.items())),self.fcsr,self.cc);effect=self.s.node('CALL',*sig);self.trace.append(('CALL',effect));self.calls.append(sig);self.memory=self.s.node('CALL-MEMORY',effect)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=self.s.node('CALL-GPR',effect,j)
        for j in range(20):self.f[j]=self.s.node('CALL-FPR',effect,j)
        for j in range(max(4,count)):self.private[self.r[29]+4*j]=self.s.node('ABI-HOME',effect,j)
        self.fcsr=self.s.node('CALL-FCSR',effect);self.cc=self.s.node('CALL-CC',effect);self.hi=self.s.node('CALL-HI',effect);self.lo=self.s.node('CALL-LO',effect)
    def run(self):
        while self.i is not None:
            if self.steps and self.i in CUTS:self.cut=self.i;return self
            self.steps+=1;assert self.steps<180;at=self.i;w=self.code[at];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visits.add(at)
            if op in(4,5,6,20,21):
                if op==6:pred=self.s.inverse(self.lt(0,self.r[rs]))
                else:pred=self.equal(self.r[rs],self.r[rt]);pred=self.s.inverse(pred)if op in(5,21)else pred
                take=self.choose(pred)
                if take or op not in(20,21):self.execute(at+1)
                self.i=at+1+S16(w)if take else at+2
            elif op==3:
                target=((p.ENTRY+4*at+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*at+8;self.execute(at+1);self.helper(target);self.i=at+2
            elif op==0 and w&63==8:
                assert rs==31 and self.r[31]==self.initial_r[31];self.execute(at+1);self.i=None
            else:self.execute(at);self.i=at+1
        assert all(self.r[j]==self.initial_r[j]for j in(*range(16,24),26,27,28,29,30,31))and self.f[20:]==self.initial_f[20:];return self
    def logical(self):
        if self.cut is None:return dict(result=self.r[2])
        at=self.cut;R,I=self.r[21],self.r[18];result=dict(owner=R,index=I,SP=self.r[29])
        if at in(63,69,110,114):
            assert self.r[19]==self.s.add(0,I,4)and self.r[20]==self.s.add(R,I,4);assert self.r[17]==223;result.update(offset=self.r[19],entry_cursor=self.r[20],terminator=self.r[17])
        if at==69:
            word=self.r[7 if self.raw else 4];assert word==self.s.node('READ',self.memory,self.r[3],4)and self.r[5]==1;result.update(bytes=self.r[16],source=self.r[3],command=word,allocation_pool=self.r[5])
        if at==84:
            assert self.r[17]==self.s.add(R,self.r[16],4);result.update(cleanup_index=self.r[16],cleanup_cursor=self.r[17])
        if at in(110,114):
            values=[self.r[j]for j in((10,9,11,8)if self.raw else(8,7,9,6))];assert values==[0x005041c8,0xfffeffff,252,239];result['constants']=values
            if at==114:result.update(source=self.r[3],destination=self.r[4 if self.raw else 2])
        return result
    def observation(self):return self.cut,self.logical(),self.memory,self.private,self.trace,self.calls,self.fcsr,self.cc,self.hi,self.lo
def check(original,raw):
    records=[];coverage=[set(),set()]
    for root in(0,*CUTS):
        for phase in(0,8):
            pending=deque([{}]);s=Symbols()
            while pending:
                choices=pending.popleft();a,b=Machine(original,s,choices,phase,root,False),Machine(raw,s,choices,phase,root,True)
                try:a.run();b.run()
                except NeedChoice as ex:
                    for v in(False,True):pending.append({**choices,ex.args[0]:v})
                    continue
                assert a.observation()==b.observation(),('Correspondence',root,phase,[j for j,(x,y)in enumerate(zip(a.observation(),b.observation()))if x!=y]);coverage[0]|=a.visits;coverage[1]|=b.visits;records.append(dict(root=root,phase=phase,end=a.cut,predicates=len(choices),calls=[hex(sig[0])for sig in a.calls]))
    assert coverage[0]==coverage[1]==set(range(147)),[sorted(set(range(147))-v)for v in coverage];return records
def main():
    row=json.loads((p.O/(LABEL+'-report.json')).read_bytes());blob,refs=p.payload(p.R/row['raw_object'],p.FN);raw=tuple(p.bound_blob(blob,refs,p.SYMBOLS));original=struct.unpack('>147I',(p.O/'original-target.bin').read_bytes());records=check(original,raw);controls=[]
    for name,word,replacement in(('allocation-size',0x240400a8,0x240400a4),('active-byte',0xa2ae0015,0xa2ae0014),('second-matrix-field',0xadb103e4,0xadb103e8),('terminator',0x241100df,0x241100de),('live-count',0x92a30014,0x92a30015),('command-mask',0x3c09fffe,0x3c09fffd),('render-mode',0x354a41c8,0x354a41c9),('destination-step',0x24840008,0x24840004)):
        bad=list(raw);bad[bad.index(word)]=replacement
        try:check(original,tuple(bad))
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective control',name))
    result=dict(candidate=LABEL,terminal_segments=len(records),segments=records,inductive_loop_headers=CUTS,all_five_back_edges_closed_without_iteration_bound=True,all_147_original_and_raw_words_reached=True,all_word32_values_and_arbitrary_public_aliases=True,arbitrary_ABI_public_and_own_home_effects=True,private_64_byte_frame_and_16_byte_incoming_homes_agree=True,allocation_failure_parse_failure_and_partial_cleanup_covered=True,live_byte_count_reload_after_allocation_and_copy=True,equal_byte_extraction_and_symmetric_comparisons_only=True,scale_float_word_transported_without_arithmetic=True,raw_fault_PC_private_alias_or_hardware_timing_claimed=False,effective_controls=controls,source_installed=False,matching_credit=0);(p.O/'closed-proof.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='segments'}),flush=True)
if __name__=='__main__':main()
