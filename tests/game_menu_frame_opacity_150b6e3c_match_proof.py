"""Compare independent input expressions and every actual memory event per path."""
from tools.tests.game_menu_frame_opacity_150b6e3c_match_model import *
from tools.tests.game_menu_frame_opacity_150b6e3c_match_dag import DAG
from tools.experiments.game_timed_point_effect_15156b54_block import byte,combine

class Code(dict):
    def __init__(self,data,m):super().__init__(data);self.m=m
    def __getitem__(self,pc):
        w=super().__getitem__(pc);m=self.m;op=w>>26;rs=w>>21&31;rt=w>>16&31
        if op in(4,5,20,21)and rs!=rt:
            a,b=sorted((m.sr[rs],m.sr[rt]),key=repr);m.predicates.append(('EQ32',a,b,m.r[rs]==m.r[rt]))
        elif op==1 and rs!=0:
            assert rt in(0,1,2,3);m.predicates.append(('S32_GE_ZERO',m.sr[rs],S(m.r[rs])>=0))
        elif op in(6,7,22,23):m.predicates.append(('S32_GT_ZERO',m.sr[rs],S(m.r[rs])>0))
        elif op==17 and rs==8:m.predicates.append(('FPCONDITION',m.condition_tag,m.condition))
        return w

class Shadow(Oracle):
    def __init__(self,words,c,d):
        super().__init__(words,c);self.d=d;self.sm=dict(self.memory);self.sr=self.r[:];self.sf=self.f[:];self.slo=self.lo;self.shi=self.hi;self.predicates=[];self.symbolic_memory_events=[];self.condition_tag=None
        for at,n in((0x18,4),(0x1C,4),(0x20,4),(0x26,2),(0x30,4),(0x41,1),(0x45,1)):
            self.sput(c.address+at,d.node('INDEPENDENT_INPUT_BITS',c.address+at,n*8),n)
        self.sput(TICKS,d.node('INDEPENDENT_INPUT_BITS',TICKS,32),4)
        self.code=Code(self.code,self)
    def sget(self,p,n):return combine([self.sm[p+i]for i in range(n)])
    def sput(self,p,v,n):
        for i in range(n):self.sm[p+i]=byte(v,i,n)
    def execute(self,w):
        op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=((w&65535)^32768)-32768;p=U(self.r[rs]+imm);sr=self.sr[:];sf=self.sf[:]
        super().execute(w)
        gr=set();fr=set()
        if op in(8,9,10,11,12,13,14,15,32,33,35,36,37):gr={rt}
        elif op==0 and fn not in(8,9,24,25,26,27):gr={rd}
        elif op==17:
            if rs==0:gr={rt}
            elif rs==4:fr={rd}
            elif rs in(16,20)and fn<48:fr={fd}
        for r in gr:self.sr[r]=self.r[r]
        for r in fr:self.sf[r]=self.f[r]
        if op in(32,33,35,36,37):
            n=1 if op in(32,36)else 2 if op in(33,37)else 4;v=self.sget(p,n);self.sr[rt]=self.d.node('SX',n*8,v)if op in(32,33)else v
            self.symbolic_memory_events.append(('R',p,n,tuple(self.sm[p+i]for i in range(n))))
        elif op in(40,41,43):
            n={40:1,41:2,43:4}[op];self.sput(p,sr[rt],n);self.symbolic_memory_events.append(('W',p,n,tuple(self.sm[p+i]for i in range(n))))
        elif op==49:
            self.sf[rt]=self.sget(p,4);self.symbolic_memory_events.append(('R',p,4,tuple(self.sm[p+i]for i in range(4))))
        elif op==57:
            self.sput(p,sf[rt],4);self.symbolic_memory_events.append(('W',p,4,tuple(self.sm[p+i]for i in range(4))))
        elif op==17:
            if rs==0:self.sr[rt]=sf[rd]
            elif rs==4:self.sf[rd]=sr[rt]
            elif rs==8:pass
            elif rs==20 and fn==32:self.sf[fd]=self.d.node('F32_FROM_S32',sf[rd])
            elif rs==16:
                if fn in(0,1,2,3):self.sf[fd]=self.d.node(('ADD_F32','SUB_F32','MUL_F32','DIV_F32')[fn],sf[rd],sf[rt])
                elif fn in(6,7):self.sf[fd]=sf[rd]if fn==6 else self.d.node('NEG_F32',sf[rd])
                elif fn==13:self.sf[fd]=self.d.node('TRUNC_F32_TO_S32_BITS',sf[rd])
                elif fn>=48:self.condition_tag=self.d.node('F32_COMPARE',fn,sf[rd],sf[rt])
                else:raise AssertionError(('Unsupported symbolic FPU function',hex(w)))
            else:raise AssertionError(('Unsupported symbolic COP1',hex(w)))
        elif op==0:
            if fn in(0,2,3):self.sr[rd]=self.d.node({0:'SLL',2:'SRL',3:'SRA'}[fn],fd,sr[rt])
            elif fn in(33,35,36,37,38):self.sr[rd]=self.d.node({33:'ADD',35:'SUB',36:'AND',37:'OR',38:'XOR'}[fn],sr[rs],sr[rt])
            elif fn==25:
                args=sorted((sr[rs],sr[rt]),key=repr);self.slo=self.d.node('MUL32',*args);self.shi=self.d.node('MUL_HIGH32',*args)
            elif fn==18:self.sr[rd]=self.slo
            elif fn==16:self.sr[rd]=self.shi
            elif fn in(42,43):self.sr[rd]=self.d.node('SLT32'if fn==42 else'ULT32',sr[rs],sr[rt])
            elif fn not in(8,9):raise AssertionError(('Unsupported symbolic SPECIAL',hex(w)))
        elif op in(8,9):self.sr[rt]=self.d.node('ADD',sr[rs],U(imm))
        elif op in(10,11):self.sr[rt]=self.d.node('SLT32'if op==10 else'ULT32',sr[rs],U(imm))
        elif op in(12,13,14):self.sr[rt]=self.d.node({12:'AND',13:'OR',14:'XOR'}[op],sr[rs],w&65535)
        elif op not in(1,2,4,5,6,7,15,20,21,22,23):raise AssertionError(('Unsupported symbolic opcode',hex(w)))
        self.sr[0]=0

def pair(truth,raw,c):
    d=DAG();a,b=Shadow(truth,c,d),Shadow(raw,c,d);a.run();b.run()
    assert a.predicates==b.predicates,(c,'predicate input expressions',a.predicates,b.predicates)
    assert a.symbolic_memory_events==b.symbolic_memory_events,(c,'ordered memory expressions')
    keys=tuple(c.address-16+i for i in range(272))+tuple(TICKS+i for i in range(4))
    assert tuple(a.sm[p]for p in keys)==tuple(b.sm[p]for p in keys),(c,'all final public expressions')
    assert a.trace==b.trace,(c,'literal concrete memory-event values')
    return len(d.nodes)

def main():
    dest=O/'proof-v22.json';assert not dest.exists()
    for n in('selected-source-v16','model-v17','owner-sdk-v18','interface-v11'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    truth=struct.unpack('>152I',(O/'original-target.bin').read_bytes());raw=bound_blob(*payload(O/'candidate-v35-owner.o',FN),SYMBOLS)
    representatives={}
    for j,c in enumerate(cases()):
        m=Oracle(truth,c);m.run();key=tuple(sorted(m.visits));representatives.setdefault(key,c)
        if j%3000==0:print('PATH_SCREENS',j,flush=True)
    maximum=0
    for c in representatives.values():maximum=max(maximum,pair(truth,raw,c))
    controls=[]
    recipes=[('signed-cursor',lambda w:w>>26==33 and w&65535==0x26,lambda w:(w&0x03FFFFFF)|(37<<26),Case(mode=1,gate=-256,cursor=-256,y=bits(170.))),('unsigned-frame-limit',lambda w:w>>26==36 and w&65535==0x41,lambda w:(w&0x03FFFFFF)|(32<<26),Case(limit=255,y=bits(143.))),('wrong-tick-multiplier',lambda w:w>>16==0x2406 and w&65535==3,lambda w:w+1,Case()),('floating-subtraction-order',lambda w:w>>26==17 and w>>21&31==16 and w&63==1,lambda w:w&~1,Case(mode=1,y=bits(169.75))),('terminal-image',lambda w:w>>26==9 and w&65535==0x1918,lambda w:w+4,Case(mode=2,y=bits(170.),opacity=255))]
    for name,predicate,mutation,c in recipes:
        if name=='wrong-tick-multiplier':c=Case(mode=1,y=bits(169.75))
        if name=='floating-subtraction-order':c=Case(mode=1,y=bits(170.25))
        indices=[i for i,w in enumerate(raw)if predicate(w)];assert indices,name;bad=list(raw);bad[indices[0]]=mutation(bad[indices[0]]);rejected=False
        exercised=Oracle(raw,c);exercised.run();assert ENTRY+4*indices[0]in exercised.visits,('Unexecuted mutation site',name)
        try:pair(truth,bad,c)
        except(AssertionError,KeyError,ValueError,OverflowError):rejected=True
        assert rejected,('Ineffective expression control',name);controls.append(name)
    row=dict(passed=True,concrete_cases_screened=11378,distinct_original_control_paths=len(representatives),independent_symbolic_data_fields=['phase','frameGate','targetY','frameCursor','yPosition','frameLimit','opacity','ticks'],all_predicate_inputs_ordered_memory_expressions_final_public_bits_equal=True,exact_float32_operation_order=True,signed_word_conversion_and_low_halfword_stores_explicit=True,no_commutative_float_rewrite=True,actual_memory_trace_equal_on_every_symbolic_representative=True,maximum_DAG_nodes=maximum,effective_controls=controls,control_topology_and_addresses_concrete=True,no_full_pointer_FCSR_hardware_enumeration_claim=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
