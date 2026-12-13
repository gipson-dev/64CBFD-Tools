"""Expression identities with independent data tags on measured control paths.

The control path and all addresses remain concrete. Integer arithmetic wraps
at 32 bits; float tags cover finite coordinates with representable conversion.
This is a scoped expression proof, not all-pointer or hardware/FCSR coverage.
"""
from tools.tests.game_sequence_sound_callback_150238d8_match_model import *
from tools.experiments.game_timed_point_effect_15156b54_block import byte,combine

class DAG:
    def __init__(self):self.nodes=[];self.ids={}
    def node(self,op,*a):
        if op in('LOW16','LOW8'):
            k=16 if op=='LOW16'else 8
            if isinstance(a[0],int):return a[0]&((1<<k)-1)
            if isinstance(a[0],tuple)and a[0][:2]==('LOW',k):return a[0]
            return('LOW',k,a[0])
        if all(isinstance(v,int)for v in a):
            if op=='ADD':return bits(floating(a[0])+floating(a[1]))
            if op=='TRUNC':return U(math.trunc(floating(a[0])))
            if op=='MUL':return U(a[0]*a[1])
            if op=='DIV':return a[0]//a[1]
            if op=='SUB':return U(a[0]-a[1])
        if op in('ADD','MUL'):a=tuple(sorted(a,key=repr))
        key=(op,*a)
        if key not in self.ids:self.ids[key]=len(self.nodes);self.nodes.append(key)
        return('E',self.ids[key])

class Shadow(Oracle):
    def __init__(self,words,c,d):
        super().__init__(words,c);self.dag=d;self.sm=dict(self.memory);self.sr=self.r[:];self.sf=self.f[:];self.sl=0;self.writes=[]
        for g in range(2):
            p=VALUES+(g*256+c.channel)*68
            for off in(0,4,8,56):self.sput(p+off,d.node('FLOAT_INPUT',p+off),4,False)
        for off in(4,6,8,10,12):self.sput(STATE+off,d.node('HALF_INPUT',STATE+off),2,False)
    def sget(self,p,n):return combine([self.sm[p+j]for j in range(n)])
    def sput(self,p,v,n,record=True):
        for j in range(n):self.sm[p+j]=byte(v,j,n)
        if record and not STACK-256<=p<STACK+512:self.writes.append((p,n,self.sget(p,n)))
    def execute(self,w):
        op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=((w&65535)^32768)-32768;p=U(self.r[rs]+imm);sr,sf=self.sr[:],self.sf[:]
        super().execute(w)
        if op in(9,12,13,15,32,33,35,36,37):self.sr[rt]=self.r[rt]
        if op==0 and fn in(0,2,3,18,33,35,37,42,43):self.sr[rd]=self.r[rd]
        if op in(35,36,37,49):
            v=self.sget(p,{35:4,36:1,37:2,49:4}[op])
            if op==49:self.sf[rt]=v
            elif not isinstance(v,int):self.sr[rt]=v
        elif op in(41,43):self.sput(p,sr[rt],2 if op==41 else 4)
        elif op==17:
            if rs==0:self.sr[rt]=sf[rd]
            elif rs==4:self.sf[rd]=sr[rt]
            elif rs==16 and fn==0:self.sf[sa]=self.dag.node('ADD',sf[rd],sf[rt])
            elif rs==16 and fn==13:self.sf[sa]=self.dag.node('TRUNC',sf[rd])
            else:raise AssertionError(('FP shadow',hex(w)))
        elif op==0:
            if fn in(33,37)and sr[rt]==0:self.sr[rd]=sr[rs]
            elif fn in(33,37)and sr[rs]==0:self.sr[rd]=sr[rt]
            elif fn==35:self.sr[rd]=self.dag.node('SUB',sr[rs],sr[rt])
            elif fn==25:self.sl=self.dag.node('MUL',sr[rs],sr[rt])
            elif fn==27:self.sl=self.dag.node('DIV',sr[rs],sr[rt])
            elif fn==18:self.sr[rd]=self.sl
        self.sr[0]=0
    def hook(self,t):
        super().hook(t);self.sm[STATE+15]=self.memory[STATE+15]
        for i in range(4):self.sput(self.r[29]+4*i,0xB5000000+i,4,False)
        self.sr=self.r[:];self.sf=self.f[:]
        for i in range(4):self.sput(MARK+i,self.memory[MARK+i],1,False)

def main():
    dest=O/'proof-v8.json';assert not dest.exists();truth=struct.unpack('>182I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/(ROOT_LABEL+'-owner.o'),FN),SYMBOLS));rows=cases()+[Case(stop=1,current=0,end=10),Case(remaining=0,step=-65536,fadeout=30),Case(remaining=100,fadein=30),Case(remaining=5,fadeout=30)]
    counts=[];vis=set()
    for c in rows:
        d=DAG();a,b=Shadow(truth,c,d),Shadow(raw,c,d);a.run();b.run()
        assert public(a.sm)==public(b.sm),(c,'symbolic memory',[(hex(p),a.sm.get(p),b.sm.get(p))for p in a.sm.keys()|b.sm.keys()if a.sm.get(p)!=b.sm.get(p)and not STACK-256<=p<STACK+512][:3])
        assert a.writes==b.writes and a.calls==b.calls and a.r[2]==b.r[2],(c,'symbolic effects',a.writes,b.writes)
        counts.append(len(d.nodes));vis.update(a.visits)
    row=dict(passed=True,case_bound_expression_paths=len(rows),runs=2*len(rows),independent_halfword_timer_duration_ramp_volume_and_float_tags=True,ordered_public_store_expressions_and_calls_equal=True,multiply_and_finite_add_commute_only=True,no_reassociation=True,maximum_DAG_nodes=max(counts),retail_words_visited=sum(ENTRY<=p<ENTRY+728 for p in vis),unvisited_retail_indices=[j for j in range(182)if ENTRY+4*j not in vis],concrete_control_addresses_and_finite_convertible_coordinates_only=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
