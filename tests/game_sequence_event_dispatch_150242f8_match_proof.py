"""Independent event-data expressions along measured concrete control/address paths.

Signed marker times and byte deltas have independent tags. The two original
helpers execute normally; symbolic priorities are observed at every call and
in the complete public memory. No all-input pointer/control claim is made.
"""
from tools.tests.game_sequence_event_dispatch_150242f8_match_model import *
from tools.experiments.game_timed_point_effect_15156b54_block import byte,combine
class DAG:
    def __init__(self):self.nodes=[];self.ids={}
    def node(self,op,*args):
        if all(isinstance(a,int)for a in args):
            if op=='ADD':return U(sum(args))
            if op=='SUB':return U(args[0]-args[1])
            if op=='SX':return U(((args[1]&((1<<args[0])-1))^(1<<(args[0]-1)))-(1<<(args[0]-1)))
            if op=='SLL':return U(args[1]<<args[0])
            if op=='SRA':return U(signed(args[1])>>args[0])
        if op=='ADD':
            # Canonical modulo-32 addition is associative and commutative.
            flat=[];constant=0
            for a in args:
                parts=self.nodes[a[1]][1:]if isinstance(a,tuple)and a[0]=='E'and self.nodes[a[1]][0]=='ADD'else(a,)
                for p in parts:
                    if isinstance(p,int):constant=U(constant+p)
                    else:flat.append(p)
            if constant:flat.append(constant)
            args=tuple(sorted(flat,key=repr))
            if not args:return 0
            if len(args)==1:return args[0]
        key=(op,*args)
        if key not in self.ids:self.ids[key]=len(self.nodes);self.nodes.append(key)
        return('E',self.ids[key])
class Shadow(Oracle):
    def __init__(self,words,c,dag):
        super().__init__(words,c);self.dag=dag;self.sm=dict(self.memory);self.sr=self.r[:];self.symbolic_calls=[];self.symbolic_snapshots=[]
        for g in range(2):
            for j in range(30):
                for k in range(MAXEVENTS):
                    p=event_base(g,j)+8*k
                    self.sput(p,dag.node('BYTE_INPUT',p),1);self.sput(p+1,dag.node('BYTE_INPUT',p+1),1);self.sput(p+2,dag.node('HALF_INPUT',p+2),2)
    def sget(self,p,n):return combine([self.sm[p+j]for j in range(n)])
    def sput(self,p,v,n):
        for j in range(n):self.sm[p+j]=byte(v,j,n)
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=((w&65535)^32768)-32768;p=U(self.r[rs]+imm);sr=self.sr[:]
        super().execute(w)
        if op in(8,9,10,11,12,13,14,15,32,33,35,36,37):self.sr[rt]=self.r[rt]
        if op==0 and fn in(0,2,3,4,6,7,16,18,32,33,34,35,36,37,38,39,42,43):self.sr[rd]=self.r[rd]
        if op in(32,33,35,36,37):
            n=1 if op in(32,36)else 2 if op in(33,37)else 4;v=self.sget(p,n)
            self.sr[rt]=self.dag.node('SX',n*8,v)if op in(32,33)else v
        elif op in(40,41,43):self.sput(p,sr[rt],{40:1,41:2,43:4}[op])
        elif op==0:
            if fn in(33,37)and sr[rt]==0:self.sr[rd]=sr[rs]
            elif fn in(33,37)and sr[rs]==0:self.sr[rd]=sr[rt]
            elif fn==33 and(not isinstance(sr[rs],int)or not isinstance(sr[rt],int)):self.sr[rd]=self.dag.node('ADD',sr[rs],sr[rt])
            elif fn==35 and(not isinstance(sr[rs],int)or not isinstance(sr[rt],int)):self.sr[rd]=self.dag.node('SUB',sr[rs],sr[rt])
            elif fn in(0,3)and not isinstance(sr[rt],int):self.sr[rd]=self.dag.node('SLL'if fn==0 else'SRA',sa,sr[rt])
            elif fn not in(0,2,3,4,6,7,8,16,18,25,26,27,33,35,36,37,38,39,42,43):raise AssertionError(('unhandled shadow integer',hex(w)))
        elif op==9 and not isinstance(sr[rs],int):self.sr[rt]=self.dag.node('ADD',sr[rs],U(imm))
        elif op not in(4,5,6,7,9,10,11,12,13,14,15,20,21,22,23):raise AssertionError(('unhandled shadow op',op,hex(w)))
        self.sr[0]=0
    def record_call(self,t):
        self.sr[31]=self.r[31];super().record_call(t);n={INSERT:7,FLUSH:2,DISPATCH:5}[t]
        a=tuple(self.sr[4+i]if i<4 else self.sget(self.r[29]+4*i,4)for i in range(n));self.symbolic_calls.append((t,a))
        if t==DISPATCH:self.symbolic_snapshots.append(public(self.sm))
    def hook(self,t):
        super().hook(t);effect(self.sm,self.case,len(self.dispatch_observations),self.calls[-1][1])
        for i in range(5):self.sput(self.r[29]+4*i,0xB5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.sr[r]=self.r[r]
def main():
    dest=O/'proof-v16.json';assert not dest.exists()and json.loads((O/'model-v14.json').read_bytes())['passed'];truth=struct.unpack('>197I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),SYMBOLS));rows=cases();maximum=0
    for j,c in enumerate(rows):
        d=DAG();a,b=Shadow(truth,c,d),Shadow(raw,c,d);a.run();b.run();assert a.calls==b.calls
        assert a.symbolic_calls==b.symbolic_calls,(c,'symbolic call arguments',[(i,x,y)for i,(x,y)in enumerate(zip(a.symbolic_calls,b.symbolic_calls))if x!=y][:2])
        assert a.symbolic_snapshots==b.symbolic_snapshots,(c,'symbolic command-boundary public state')
        aa,bb=public(a.sm),public(b.sm);assert aa==bb,(c,'symbolic public',[(hex(p),aa.get(p),bb.get(p))for p in sorted(aa.keys()|bb.keys())if aa.get(p)!=bb.get(p)][:4]);maximum=max(maximum,len(d.nodes))
        if j%50==0:print('EXPRESSION CASES',j,flush=True)
    row=dict(passed=True,case_bound_expression_paths=len(rows),runs=2*len(rows),independent_signed_marker_halfwords_tag_and_delta_bytes=True,full_word_modulo_time_addition=True,both_actual_original_helpers_symbolically_connected=True,every_insert_flush_dispatch_argument_and_public_command_boundary_expression_equal=True,complete_public_symbolic_memory_equal=True,maximum_DAG_nodes=maximum,concrete_control_addresses_and_data_dependent_sort_paths=True,all_input_pointer_control_hardware_enumeration_not_claimed=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
