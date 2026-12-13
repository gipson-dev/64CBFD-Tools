"""Case-bound mask expressions, with the machine's modulo-32 shift explicit."""
from tools.tests.game_actor_dependency_order_1502bee4_match_model import *
from tools.experiments.game_timed_point_effect_15156b54_block import byte,combine
from tools.tests.game_animation_timeline_oracle import signed
class DAG:
    def __init__(self):self.nodes=[];self.ids={}
    def node(self,op,*args):
        if op=='SLLV':
            value,amount=args;amount=self.node('AND',amount,31);args=(value,amount)
        if all(isinstance(a,int)for a in args):
            if op=='ADD':return U(sum(args))
            if op=='SUB':return U(args[0]-args[1])
            if op=='AND':return U(args[0]&args[1])
            if op=='OR':return U(args[0]|args[1])
            if op=='XOR':return U(args[0]^args[1])
            if op=='SX':return U(((args[1]&((1<<args[0])-1))^(1<<(args[0]-1)))-(1<<(args[0]-1)))
            if op=='SLL':return U(args[1]<<args[0])
            if op=='SRA':return U(signed(args[1])>>args[0])
            if op=='SLLV':return U(args[0]<<(args[1]&31))
        if op in('ADD','AND','OR'):
            flat=[];constant=0xFFFFFFFF if op=='AND'else 0
            for a in args:
                parts=self.nodes[a[1]][1:]if isinstance(a,tuple)and a[0]=='E'and self.nodes[a[1]][0]==op else(a,)
                for p in parts:
                    if isinstance(p,int):constant=U(constant+p)if op=='ADD'else constant&p if op=='AND'else constant|p
                    else:flat.append(p)
            if op=='AND'and constant==0:return 0
            if op!='ADD':flat=list(set(flat))
            if constant!=(0xFFFFFFFF if op=='AND'else 0):flat.append(constant)
            args=tuple(sorted(flat,key=repr))
            if not args:return 0xFFFFFFFF if op=='AND'else 0
            if len(args)==1:return args[0]
        key=(op,*args)
        if key not in self.ids:self.ids[key]=len(self.nodes);self.nodes.append(key)
        return('E',self.ids[key])
class Shadow(Oracle):
    def __init__(self,words,c,dag):
        super().__init__(words,c);self.dag=dag;self.sm=dict(self.memory);self.sr=self.r[:];self.symbolic_calls=[];self.symbolic_snapshots=[]
        for i in range(26):
            self.sput(actor(i),dag.node('WORD_INPUT',actor(i)),4);self.sput(actor(i)+0x274,dag.node('BYTE_INPUT',actor(i)+0x274),1)
    def sget(self,p,n):return combine([self.sm[p+j]for j in range(n)])
    def sput(self,p,v,n):
        for j in range(n):self.sm[p+j]=byte(v,j,n)
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=((w&65535)^32768)-32768;p=U(self.r[rs]+imm);sr=self.sr[:];before_events=len(self.events)
        super().execute(w)
        if op in(8,9,10,11,12,13,14,15,32,33,35,36,37):self.sr[rt]=self.r[rt]
        if op==0 and fn in(0,2,3,4,6,7,16,18,32,33,34,35,36,37,38,39,42,43):self.sr[rd]=self.r[rd]
        if op in(32,33,35,36,37):
            n=1 if op in(32,36)else 2 if op in(33,37)else 4;v=self.sget(p,n);self.sr[rt]=self.dag.node('SX',n*8,v)if op in(32,33)else v
        elif op in(40,41,43):self.sput(p,sr[rt],{40:1,41:2,43:4}[op])
        elif op in(42,46,63):
            # Only bzero's actual zero stores use these wider/partial forms.
            assert self.current_pc in helper_code()and rt==0
            stores=[e for e in self.events[before_events:]if e[0]=='W'];assert stores,(hex(w),self.events[before_events:])
            for _,address,n,_ in stores:
                for j in range(n):assert self.memory[address+j]==0;self.sm[address+j]=0
        elif op==0:
            if fn in(33,37)and sr[rt]==0:self.sr[rd]=sr[rs]
            elif fn in(33,37)and sr[rs]==0:self.sr[rd]=sr[rt]
            elif fn in(33,35,36,37,38)and(not isinstance(sr[rs],int)or not isinstance(sr[rt],int)):self.sr[rd]=self.dag.node({33:'ADD',35:'SUB',36:'AND',37:'OR',38:'XOR'}[fn],sr[rs],sr[rt])
            elif fn==4:self.sr[rd]=self.dag.node('SLLV',sr[rt],sr[rs])
            elif fn in(0,3)and not isinstance(sr[rt],int):self.sr[rd]=self.dag.node('SLL'if fn==0 else'SRA',sa,sr[rt])
            elif fn in(25,26,27):assert isinstance(sr[rs],int)and isinstance(sr[rt],int),('Only concrete topology arithmetic is claimed',hex(w))
            elif fn not in(0,2,3,6,7,8,16,18,33,35,36,37,38,39,42,43):raise AssertionError(('Unhandled shadow integer',hex(w)))
        elif op==9 and not isinstance(sr[rs],int):self.sr[rt]=self.dag.node('ADD',sr[rs],U(imm))
        elif op in(12,13,14)and not isinstance(sr[rs],int):self.sr[rt]=self.dag.node({12:'AND',13:'OR',14:'XOR'}[op],sr[rs],w&65535)
        elif op not in(4,5,6,7,8,9,10,11,12,13,14,15,20,21,22,23):raise AssertionError(('Unhandled shadow op',op,hex(w)))
        self.sr[0]=0
    def record_call(self,t):
        self.sr[31]=self.r[31];super().record_call(t);n=ARGC[t];args=tuple(self.sr[4+i]if i<4 else self.sget(self.r[29]+4*i,4)for i in range(n));self.symbolic_calls.append((t,args));self.symbolic_snapshots.append(public(self.sm))
    def hook(self,t):
        super().hook(t);args=self.calls[-1][1];ordinal=sum(k!=BZERO for k,_ in self.calls);occurrence=sum(k==t for k,_ in self.calls);effect(self.sm,self.case,t,args,ordinal,occurrence)
        for i in range(5):self.sput(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.sr[reg]=self.r[reg]
def pair(truth,raw,c):
    d=DAG();a,b=Shadow(truth,c,d),Shadow(raw,c,d);a.run();b.run();assert a.calls==b.calls
    assert a.symbolic_calls==b.symbolic_calls,(c,'symbolic child arguments')
    assert a.symbolic_snapshots==b.symbolic_snapshots,(c,'entire public expressions at every child boundary')
    aa,bb=public(a.sm),public(b.sm);assert aa==bb,(c,'public expressions',[(hex(p),aa.get(p),bb.get(p))for p in sorted(aa.keys()|bb.keys())if aa.get(p)!=bb.get(p)][:4]);return len(d.nodes)
def main():
    dest=O/'proof-v14.json';assert not dest.exists()and json.loads((O/'model-v9.json').read_bytes())['passed'];truth=struct.unpack('>176I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),SYMBOLS));rows=cases();maximum=0
    for j,c in enumerate(rows):
        maximum=max(maximum,pair(truth,raw,c))
        if j%25==0:print('EXPRESSION CASES',j,flush=True)
    mask=next(i for i,w in enumerate(raw)if w>>26==12 and w&65535==31);bad=list(raw);bad[mask]=(bad[mask]&0xFFFF0000)|15;rejected=False
    try:pair(truth,bad,Case(pattern=1,masks=4,enable=255))
    except AssertionError:rejected=True
    assert rejected,'Wrong four-bit mask did not change the expression proof'
    row=dict(passed=True,case_bound_expression_paths=len(rows),runs=2*len(rows),independent_mask_byte_and_active_word_inputs=True,SLLV_modulo32_and_explicit_AND31_idempotence_canonicalized=True,modulo_word_addition_and_commutative_associative_OR=True,actual_original_bzero_symbolically_connected=True,all_child_arguments_all_public_call_boundary_expressions_and_final_memory_equal=True,effective_wrong_shift_mask_control=True,maximum_DAG_nodes=maximum,dependency_topology_control_and_addresses_remain_concrete=True,all_input_pointer_control_or_hardware_enumeration_not_claimed=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
