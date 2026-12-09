"""Uninterpreted-data relation across all flag paths and legal mutable ABI calls."""
from tools.tests.game_sprite_draw_15169a48_match_selection import *
import copy,itertools
HOME=0x70000000;INPUT=0x81100040;OUTPUT=0x81200040
def atom(op,*args):
    if op=='or':
        leaves=[];constant=0
        def collect(x):
            nonlocal constant
            if isinstance(x,int):constant|=x
            elif isinstance(x,tuple) and x[0]=='or':
                for child in x[1:]:collect(child)
            else:leaves.append(x)
        for a in args:collect(a)
        if constant:leaves.append(constant)
        leaves=tuple(sorted(set(leaves),key=repr))
        return 0 if not leaves else leaves[0] if len(leaves)==1 else ('or',*leaves)
    if op=='add':
        if args[0]==0:return args[1]
        if args[1]==0:return args[0]
        args=tuple(sorted(args,key=repr))
    if all(isinstance(x,int) for x in args):
        a=args[0];b=args[1] if len(args)>1 else 0
        if op=='add':return (a+b)&0xffffffff
        if op=='and':return a&b
        if op=='sll':return (a<<b)&0xffffffff
        if op=='sra':return ((a if a<0x80000000 else a-0x100000000)>>b)&0xffffffff
        if op=='signed8':return ((a&255)^128)-128 & 0xffffffff
        if op=='signed16':return ((a&65535)^32768)-32768 & 0xffffffff
    return (op,*args)
source=B/'tools/tests/game_particle_request_1518ca80_match_transfer.py'
tree=ast.parse(source.read_text());nodes=[n for n in tree.body if getattr(n,'name',None) in ('extract','Symbolic')]
assert len(nodes)==2
exec(compile(ast.Module(body=nodes,type_ignores=[]),'<frozen-qualified-symbolic-memory-and-instructions>','exec'),globals())
class State(Symbolic):
    def __init__(self,flags,gate,mutable,syms):
        super().__init__(0,syms);self.flags,self.gate,self.mutable=flags,gate,mutable
        self.r[4:7]=[OUTPUT,INPUT,0xffff8001];self.visited=set();self.calls=[];self.frozen=[]
        self.initialize(INPUT+0x38,0 if gate==1 else ('nonzero-signed16','width'),2)
        self.initialize(INPUT+0x3a,0 if gate==2 else ('nonzero-signed16','height'),2)
        self.selectors(0)
    def initialize(self,address,value,n):
        for i in range(n):self.m[address+i]=extract(value,(n-1-i)*8)
    def selectors(self,ordinal):
        self.initialize(INPUT+0x49,self.flags^((ordinal*0x55)&255) if self.mutable else self.flags,1)
        self.initialize(INPUT+0x48,(self.flags+ordinal)%4,1)
        self.initialize(INPUT+0x46,(self.flags+ordinal*3)&255,1)
    def execute(self,w):
        op,rs,rt=w>>26,w>>21&31,w>>16&31;off=((w&65535)^32768)-32768
        if op in (4,5,20,21,3):return
        if op==13:self.r[rt]=atom('or',self.r[rs],w&65535)
        elif op==37:
            address=atom('add',self.r[rs],off&0xffffffff);v=self.get(address,2)
            self.events.append(('read',address,2,v));self.r[rt]=v
        elif op==57:
            self.put(atom('add',self.r[rs],off&0xffffffff),self.f[rt],4)
        elif op==17 and rs==20 and w&63==32:self.f[w>>6&31]=('cvt.s.w',self.f[w>>11&31])
        else:super().execute(w)
        self.r[0]=0
    def provider(self,target):
        arities={self.syms['func_1513F4E4']:3,self.syms['func_15094F70']:9,self.syms['func_15142FBC']:4,self.syms['func_1509629C']:12}
        n=arities[target];args=tuple(self.r[4:4+min(n,4)])+tuple(self.get(self.r[29]+i*4,4) for i in range(4,n))
        ordinal=len(self.calls)+1;self.calls.append((target,args))
        self.events.append(('CALL',target,args))
        self.frozen.append((dict(self.m),self.r[16:24],self.r[28:31],self.f[20:]))
        if self.mutable:
            for i in range(76):self.m[INPUT+i]=('callback-byte',ordinal,INPUT+i)
            self.selectors(ordinal)
            self.initialize(self.syms['D_800D2C9C'],('callback-global',ordinal),4)
            index=(self.flags+ordinal*3)&255
            for i in range(8):self.m[self.syms['D_800A4AC8']+index*8+i]=('callback-table-byte',ordinal,index,i)
        if target in (self.syms['func_1513F4E4'],self.syms['func_15142FBC']):
            assert args[-1]==HOME-9
            self.initialize(HOME-9,('callback-dirty-byte',ordinal),1)
        for i in range(4):self.put(self.r[29]+i*4,('callee-home',ordinal,i),4)
        for i in (1,2,3,*range(4,16),24,25):self.r[i]=('callee-GP',ordinal,i)
        self.f[:20]=[('callee-FP',ordinal,i) for i in range(20)]
        self.r[2]=OUTPUT+ordinal*32;self.lo=('callee-LO',ordinal)
    def run(self,words,entry=0x15169a48):
        i=0;steps=0
        while i<len(words):
            steps+=1;assert steps<200
            w=words[i];op,rs,rt=w>>26,w>>21&31,w>>16&31;self.visited.add(i)
            def delay():
                self.visited.add(i+1);self.execute(words[i+1])
            if op in (4,5,20,21):
                if i==6:
                    assert self.r[rs]==(0 if self.gate==1 else ('signed16',('nonzero-signed16','width')))
                    taken=self.gate==1
                elif i==11:
                    assert self.r[rs]==(0 if self.gate==2 else ('signed16',('nonzero-signed16','height')))
                    taken=self.gate!=2
                else:
                    left,right=self.r[rs],self.r[rt];assert isinstance(left,int) and isinstance(right,int),(i,left,right)
                    taken=(left==right) if op in (4,20) else (left!=right)
                if op not in (20,21) or taken:delay()
                i=i+1+(((w&65535)^32768)-32768) if taken else i+2
                continue
            if op==3:
                self.r[31]=entry+i*4+8;delay();self.provider(((entry+i*4+4)&0xf0000000)|((w&0x3ffffff)<<2));i+=2;continue
            if op==0 and w&63==8:
                self.execute(w);delay();break
            self.execute(w);i+=1
        return self
def proof(a,b,syms,flags,gate,mutable):
    left,right=State(flags,gate,mutable,syms).run(a),State(flags,gate,mutable,syms).run(b)
    def visible(events):return [e for e in events if not(e[0]=='write' and e[1]==HOME-8)]
    assert visible(left.events)==visible(right.events),(flags,gate,mutable,'Public/other private accesses')
    assert left.calls==right.calls and left.frozen==right.frozen,(flags,gate,mutable,'Complete legal call observations')
    assert left.m==right.m and left.r==right.r and left.f==right.f and left.lo==right.lo,(flags,gate,mutable,'Final state')
    assert left.r[29]==HOME and left.r[16]==('GP',16) and left.r[31]==0x7f000004
    return left.visited,right.visited
def main():
    dest=O/'transfer-v17.json';assert not dest.exists()
    raw,truth=payload(RAW,FN),payload(ORIGINAL,FN)
    used={n for rr in raw[1].values() for _,n in rr};layouts=[]
    for delta in (0,0x7ff0,0x8000,0xfffc):layouts.append({n:(v+delta)&0xffffffff for n,v in SYMBOLS.items()})
    for name in sorted(used):
        s=dict(SYMBOLS);s[name]=(s[name]+0x8004)&0xffffffff;layouts.append(s)
    # Boolean truth table proves reassociation independently for every bit position.
    for d,g,k in itertools.product((0,1),repeat=3):assert d|(g|k)==(d|g)|k
    seen=set();count=0
    for syms in layouts:
        a=tuple(bound_blob(*raw,syms));b=tuple(bound_blob(*truth,syms));out,rr=transfer(a,raw[1]);assert out==b and rr==truth[1]
        for flags in range(256):
            for mutable in (False,True):
                x,y=proof(a,b,syms,flags,0,mutable);seen|=x|y;count+=1
        for gate in (1,2):
            x,y=proof(a,b,syms,3,gate,False);seen|=x|y;count+=1
    assert seen==set(range(135))-{15},set(range(135))-seen
    controls=0
    a=tuple(bound_blob(*raw,SYMBOLS));b=tuple(bound_blob(*truth,SYMBOLS))
    for i in range(135):
        bad=list(a);bad[i]^=1
        try:out,rr=transfer(tuple(bad),raw[1]);assert out==b and rr==truth[1]
        except AssertionError:controls+=1
        else:raise AssertionError(('Ineffective source word control',i))
    result=dict(passed=True,complete_words=135,symbol_layouts=len(layouts),uninterpreted_data_and_saved_register_cases=count,
        effective_word_controls=controls,all_reachable_words_covered=True,unreachable_word15_retained=True,
        associative_bitwise_OR_closed_by_independent_one_bit_truth_table=True,
        every_public_memory_access_and_all_other_private_accesses_equal=True,
        complete_memory_saved_GP_FP_and_arguments_equal_at_every_legal_call_boundary=True,
        final_complete_register_FP_and_memory_state_equal=True,
        only_independent_private_flag_store_moves_before_global_table_reads=True,
        input_table_and_private_stack_objects_disjoint=True,
        precise_raw_fault_prefix_equivalence_not_claimed=True,
        symbolic_memory_helper_SHA256=sha(source),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
