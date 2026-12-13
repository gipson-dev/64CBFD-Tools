"""Case-bound scalar and IEEE operation trees with five original helpers."""
from tools.tests.game_projected_actor_sprite_1502c408_match_model import *
from tools.experiments.game_timed_point_effect_15156b54_block import byte,combine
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
        super().__init__(words,c);self.dag=dag;self.sm=dict(self.memory);self.sr=self.r[:];self.sf=self.f[:];self.symbolic_calls=[];self.symbolic_snapshots=[];self.symbolic_packets=[]
        if 0<=c.slot<26:
            p=actor(c);self.sput(p,dag.node('ACTIVE_WORD_INPUT',p),4);self.sput(p+7,dag.node('ALPHA_BYTE_INPUT',p+7),1);self.sput(p+0x122,dag.node('WIDTH_BYTE_INPUT',p+0x122),1)
            for at in(0x14,0x18,0x1C):self.sput(p+at,dag.node('FINITE_WORD_CONVERTIBLE_F32_INPUT',p+at),4)
    def sget(self,p,n):return combine([self.sm[p+i]for i in range(n)])
    def sput(self,p,v,n):
        for i in range(n):self.sm[p+i]=byte(v,i,n)
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=((w&65535)^32768)-32768;p=U(self.r[rs]+imm);sr=self.sr[:];sf=self.sf[:]
        super().execute(w)
        if op in(8,9,10,11,12,13,14,15,32,33,35,36,37):self.sr[rt]=self.r[rt]
        if op==0 and fn in(0,2,3,4,6,7,16,18,32,33,34,35,36,37,38,39,42,43):self.sr[rd]=self.r[rd]
        if op in(32,33,35,36,37):
            n=1 if op in(32,36)else 2 if op in(33,37)else 4;v=self.sget(p,n);self.sr[rt]=self.dag.node('SX',n*8,v)if op in(32,33)else v
        elif op in(40,41,43):self.sput(p,sr[rt],{40:1,41:2,43:4}[op])
        elif op==49:self.sf[rt]=self.sget(p,4)
        elif op==57:self.sput(p,sf[rt],4)
        elif op==17:
            if rs==0:self.sr[rt]=sf[rd]
            elif rs==4:self.sf[rd]=sr[rt]
            elif rs==8:pass
            elif rs in(16,20):
                if rs==20 and fn==32:self.sf[sa]=self.dag.node('F32_FROM_S32',sf[rd])
                elif rs==16 and fn in(0,1,2,3):self.sf[sa]=self.dag.node(('ADD_F32','SUB_F32','MUL_F32','DIV_F32')[fn],sf[rd],sf[rt])
                elif rs==16 and fn in(6,7):self.sf[sa]=sf[rd]if fn==6 else self.dag.node('NEG_F32',sf[rd])
                elif rs==16 and fn==13:self.sf[sa]=self.dag.node('TRUNC_F32_TO_S32_BITS',sf[rd])
                elif rs==16 and 48<=fn<=63:pass
                else:raise AssertionError(('Unhandled symbolic FP operation',hex(w)))
            else:raise AssertionError(('Unhandled COP1 format',hex(w)))
        elif op==0:
            if fn in(33,37)and sr[rt]==0:self.sr[rd]=sr[rs]
            elif fn in(33,37)and sr[rs]==0:self.sr[rd]=sr[rt]
            elif fn in(33,35,36,37,38)and(not isinstance(sr[rs],int)or not isinstance(sr[rt],int)):self.sr[rd]=self.dag.node({33:'ADD',35:'SUB',36:'AND',37:'OR',38:'XOR'}[fn],sr[rs],sr[rt])
            elif fn in(0,2,3)and not isinstance(sr[rt],int):self.sr[rd]=self.dag.node({0:'SLL',2:'SRL',3:'SRA'}[fn],sa,sr[rt])
            elif fn in(25,26,27):assert isinstance(sr[rs],int)and isinstance(sr[rt],int),'Only concrete index arithmetic is claimed'
            elif fn not in(0,2,3,6,7,8,16,18,33,35,36,37,38,39,42,43):raise AssertionError(('Unhandled integer instruction',hex(w)))
        elif op==9 and not isinstance(sr[rs],int):self.sr[rt]=self.dag.node('ADD',sr[rs],U(imm))
        elif op in(12,13,14)and not isinstance(sr[rs],int):self.sr[rt]=self.dag.node({12:'AND',13:'OR',14:'XOR'}[op],sr[rs],w&65535)
        elif op not in(4,5,6,7,8,9,10,11,12,13,14,15,20,21,22,23):raise AssertionError(('Unhandled integer operation',op,hex(w)))
        self.sr[0]=0
    def record_call(self,t):
        self.sr[31]=self.r[31];super().record_call(t)
        if t==PROJECT:a=(self.sf[12],self.sf[14],self.sr[6],self.sr[7],*(self.sget(self.r[29]+i,4)for i in(16,20,24,28)))
        else:a=tuple(self.sr[4+i]if i<4 else self.sget(self.r[29]+4*i,4)for i in range(ARGC[t]))
        self.symbolic_calls.append((t,a));self.symbolic_snapshots.append(tuple(self.sm[p]for p in KEYS))
        if t in(PREPARE,DESCRIBE,RENDER,DRAW):
            p=self.calls[-1][1][{PREPARE:3,DESCRIBE:2,RENDER:1,DRAW:1}[t]];self.symbolic_packets.append((t,p,tuple(self.sm[p+i]for i in range(20))))
    def hook(self,t):
        super().hook(t);a=self.calls[-1][1];effect(self.sm,self.case,t,a)
        if t==TRANSFORM:
            for i,p in enumerate(a[4:]):self.sput(p,self.dag.node('TRANSFORM_F32_OUTPUT',i),4)
        for i in range(5):self.sput(self.r[29]+4*i,0xB5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.sr[reg]=self.r[reg]
        self.sf[:20]=self.f[:20]
def pair(truth,raw,c):
    d=DAG();a,b=Shadow(truth,c,d),Shadow(raw,c,d);a.run();b.run();assert a.calls==b.calls,(c,'concrete paths/calls')
    assert a.symbolic_calls==b.symbolic_calls,(c,'symbolic actual helper arguments')
    assert a.symbolic_packets==b.symbolic_packets,(c,'all20 private packet expressions')
    assert a.symbolic_snapshots==b.symbolic_snapshots,(c,'every public expression at every child boundary')
    assert tuple(a.sm[p]for p in KEYS)==tuple(b.sm[p]for p in KEYS),(c,'final public expressions')
    return len(d.nodes)
def main():
    dest=O/'proof-v13.json';assert not dest.exists()and json.loads((O/'model-v10.json').read_bytes())['passed'];truth=struct.unpack('>128I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v5-owner.o',FN),SYMBOLS));maximum=0;rows=cases()
    for j,c in enumerate(rows):
        maximum=max(maximum,pair(truth,raw,c))
        if j%25==0:print('EXPRESSION CASES',j,flush=True)
    controls=[]
    for name,pred,change in(('signed-width',lambda w:w>>26==36 and w&65535==0x122,lambda w:(w&0x03FFFFFF)|(32<<26)),('subtract-vertical-offset',lambda w:w>>26==17 and w>>21&31==16 and w&63==0,lambda w:w|1)):
        indices=[i for i,w in enumerate(raw)if pred(w)];assert indices,name;bad=list(raw);bad[indices[0]]=change(bad[indices[0]]);rejected=False
        try:pair(truth,bad,Case(width=255,frame=-32768,projection=3))
        except(AssertionError,KeyError,ValueError,OverflowError):rejected=True
        assert rejected,('Ineffective symbolic control',name);controls.append(name)
    row=dict(passed=True,case_bound_expression_paths=len(rows),runs=2*len(rows),independent_active_alpha_width_and_finite_word_convertible_position_inputs=True,independent_transform_f32_outputs=True,IEEE_operation_order_preserved_no_commutative_float_rewriting=True,word_truncation_and_low16_packet_conversion_explicit=True,all_five_original_helpers_symbolically_connected=True,all_helper_arguments_all20_packet_bytes_every_public_boundary_and_final_public_expressions_equal=True,effective_controls=controls,maximum_DAG_nodes=maximum,control_topology_addresses_frame_and_definition_indices_remain_concrete=True,all_input_pointer_control_FCSR_or_hardware_enumeration_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
