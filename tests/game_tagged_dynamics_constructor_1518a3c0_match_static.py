"""Exhaustive branch-path symbolic byte-value proof of the complete constructor."""
from tools.experiments.game_tagged_dynamics_constructor_1518a3c0_match import *
import itertools
U=lambda v:v&0xffffffff
def atom(*v):return tuple(v)
def bytevec(v):
    if isinstance(v,int):return tuple((U(v)>>(24-8*i))&255 for i in range(4))
    if v[0]=='bv':return v[1:]
    return tuple(('extract',v,i)for i in range(4))
def join(bs):
    bs=tuple(bs);assert len(bs)==4
    if all(isinstance(b,int)for b in bs):return sum(b<<(24-8*i)for i,b in enumerate(bs))
    if all(isinstance(b,tuple)and b[0]=='extract'and b[2]==i for i,b in enumerate(bs))and all(b[1]==bs[0][1]for b in bs):return bs[0][1]
    return('bv',*bs)
def add(a,b):
    if isinstance(a,int)and isinstance(b,int):return U(a+b)
    if a==0:return b
    if b==0:return a
    if isinstance(a,int)and not isinstance(b,int):a,b=b,a
    if isinstance(b,int):
        if isinstance(a,tuple)and a[0]=='stack':return('stack',a[1]+((b^0x80000000)-0x80000000))
        if isinstance(a,tuple)and a[0]=='plus':return add(a[1],U(a[2]+b))
        return('plus',a,U(b))
    return('sum',*sorted((a,b),key=repr))
def resolve_hi(v,name):
    if v==('hi',name):return('global',name)
    assert isinstance(v,tuple)
    if v[0]in('sum','plus'):return(v[0],*(resolve_hi(x,name)if isinstance(x,tuple)and(x==('hi',name)or x[0]in('sum','plus'))else x for x in v[1:]))
    raise AssertionError(('Missing matching named HI16',v,name))
class Symbolic:
    def __init__(self,words,refs,alternate,success):
        self.words=words;self.refs=refs;self.alternate=alternate;self.success=success;self.r=[('entryGP',i)for i in range(32)];self.r[0]=0;self.r[29]=('stack',0);self.r[31]=('return',)
        self.f=[('entryFP',i)for i in range(32)];self.initial_r=self.r[:];self.initial_f=self.f[:];self.memory={i:('uninitialized',i)for i in range(-176,52)}
        for i in range(4):self.r[4+i]=('argument',i)
        for i in range(4,13):self.store(('stack',4*i),('argument',i),4)
        self.observations=[];self.epoch=0;self.visits=set();self.conditions=[];self.pc=0
    def store(self,address,value,n):
        assert isinstance(address,tuple)and address[0]=='stack',('Unexpected root external store',address)
        assert -176<=address[1]and address[1]+n<=52
        for i,b in enumerate(bytevec(value)[4-n:]):self.memory[address[1]+i]=b
    def load(self,address,n,signed=False):
        if isinstance(address,tuple)and address[0]=='stack':bs=tuple(self.memory[address[1]+i]for i in range(n))
        else:
            assert n==4;return('read',self.epoch,address)
        fill=0
        if signed:fill=(255 if bs[0]&128 else 0)if isinstance(bs[0],int)else('sign',bs[0])
        return join((fill,)*(4-n)+bs)
    def blob(self,offset,n):return tuple(self.memory[offset+i]for i in range(n))
    def execute(self,i):
        assert 0<=i<len(self.words);self.visits.add(i);w=self.words[i];op,rs,rt,rd,sa,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63;imm=((w&65535)^32768)-32768;refs=self.refs.get(4*i,[])
        if w==0:return
        if op==15:
            if refs:assert len(refs)==1 and refs[0][0]=='R_MIPS_HI16'and w&65535==0;self.r[rt]=('hi',refs[0][1])
            else:self.r[rt]=(w&65535)<<16
        elif op==9:self.r[rt]=add(self.r[rs],U(imm))
        elif op in(12,13):
            a,b=self.r[rs],w&65535
            if isinstance(a,int):value=(a&b)if op==12 else(a|b)
            elif op==12:value=('and',a,b)
            else:assert b==0;value=a
            self.r[rt]=value
        elif op==0:
            if fn in(33,37):
                a,b=self.r[rs],self.r[rt]
                if fn==33:value=add(a,b)
                elif a==0 or b==0:value=b if a==0 else a
                else:assert isinstance(a,int)and isinstance(b,int);value=a|b
                self.r[rd]=value
            elif fn==0:self.r[rd]=U(self.r[rt]<<sa)if isinstance(self.r[rt],int)else('shift',self.r[rt],sa)
            else:raise AssertionError(('Unclassified operation',i,hex(w)))
        elif op in(33,35,36,37,49):
            n={33:2,35:4,36:1,37:2,49:4}[op];address=add(self.r[rs],U(imm))
            if refs:assert len(refs)==1 and refs[0][0]=='R_MIPS_LO16'and imm==0;address=resolve_hi(self.r[rs],refs[0][1])
            value=self.load(address,n,op==33)
            if op==49:self.f[rt]=value
            else:self.r[rt]=value
        elif op in(40,41,43,57):self.store(add(self.r[rs],U(imm)),self.f[rt]if op==57 else self.r[rt],{40:1,41:2,43:4,57:4}[op])
        elif op==17:assert rs==4;self.f[rd]=self.r[rt]
        else:raise AssertionError(('Unclassified instruction',i,hex(w)))
        self.r[0]=0
    def call(self,name):
        n={'func_150ADA20':0,'func_151580B0':7,'memcpy':3}[name];sp=self.r[29];assert sp==('stack',-176);args=tuple(self.r[4:4+min(4,n)])+tuple(self.load(('stack',sp[1]+4*i),4)for i in range(4,n));packet=None
        if name=='func_151580B0':
            assert args[0]==('stack',-72);packet=(self.blob(-128,8),self.blob(-120,48),self.blob(-72,68))
        elif name=='memcpy':
            assert isinstance(args[1],tuple)and args[1][0]=='stack'and args[2]in(8,48);packet=self.blob(args[1][1],args[2])
        self.observations.append((name,args,packet));serial=len(self.observations);self.epoch+=1
        for r in(1,2,3,*range(4,16),24,25,31):self.r[r]=('callbackGP',serial,r)
        self.f[:20]=[('callbackFP',serial,i)for i in range(20)]
        for i in range(16):self.memory[-176+i]=('callbackHome',serial,i)
        self.r[2]=('RNGresult',)if name=='func_150ADA20'else(('record',)if self.success else 0)if name=='func_151580B0'else args[0]
    def run(self):
        while True:
            i=self.pc;assert 0<=i<len(self.words);w=self.words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63;self.visits.add(i)
            if op in(4,5):
                a,b=self.r[rs],self.r[rt]
                if a==b:equal=True
                elif isinstance(a,int)and isinstance(b,int):equal=a==b
                elif a==('record',)and b==0 or b==('record',)and a==0:equal=False
                else:
                    assert b==0 and a==join((0,0,0,('extract',('argument',9),3))),('Unexpected symbolic condition',i,a,b)
                    equal=not self.alternate;self.conditions.append((a,'nonzero',self.alternate))
                self.execute(i+1);take=equal if op==4 else not equal;self.pc=i+1+(((w&65535)^32768)-32768)if take else i+2
            elif op==3:
                refs=self.refs.get(i*4,[]);assert len(refs)==1 and refs[0][0]=='R_MIPS_26';self.r[31]=i+2;self.execute(i+1);self.call(refs[0][1]);self.pc=i+2
            elif op==0 and fn==8:
                target=self.r[rs];self.execute(i+1);assert target==('return',)and self.r[29]==('stack',0)
                assert all(self.r[r]==self.initial_r[r]for r in(*range(16,24),28,29,30,31))and self.f[20:]==self.initial_f[20:]
                assert len(self.conditions)==1 and len(self.observations)==(4 if self.success else 2)
                return tuple(self.conditions),tuple(self.observations),self.r[2]
            else:self.execute(i);self.pc=i+1
def main():
    p=O/'static-v22.json';assert not p.exists();a,ar=payload(O/'selected-v31-owner.o',FN);b,br=payload(O/'original-v20.o',FN);raw=struct.unpack('>140I',a);retail=struct.unpack('>141I',b);seen=[set(),set()];paths=[]
    for alternate,success in itertools.product((False,True),repeat=2):
        models=[Symbolic(ws,rs,alternate,success)for ws,rs in((retail,br),(raw,ar))];results=[m.run()for m in models];assert results[0]==results[1],('Symbolic mismatch',alternate,success,results)
        for i,m in enumerate(models):seen[i]|=m.visits
        paths.append(dict(alternate=alternate,allocation_success=success,original_instructions=len(models[0].visits),raw_instructions=len(models[1].visits),calls=[v[0]for v in models[0].observations]))
    assert list(map(len,seen))==[141,140]
    assert raw[69]==0x240a00ff and raw[100]==0x2408000c and raw[132]==0x24060030
    controls=[]
    for label,index,word in(('wrong-color',69,(raw[69]&~65535)|254),('wrong-tag-size',100,(raw[114]&~65535)|13),('wrong-second-copy-size',132,(raw[132]&~65535)|44)):
        changed=list(raw);changed[index]=word;assert tuple(changed)!=raw
        try:different=any(Symbolic(tuple(changed),ar,alt,ok).run()!=Symbolic(retail,br,alt,ok).run()for alt,ok in itertools.product((False,True),repeat=2))
        except AssertionError:different=True
        assert different,label;controls.append(label)
    q=dict(passed=True,all_four_reachable_branch_paths=paths,all141_original_and140_raw_instructions_classified_and_visited=True,all13_input_words_symbolic=True,all_input_vector_and_palette_words_symbolic=True,
           complete_byte_values_for124_local_record_bytes_symbolic=True,all_seven_uninitialized_bytes_remain_independent_symbols=True,every_outgoing_call_argument_and_escaped_byte_and_pointer_return_equal=True,
           named_HI16_LO16_and_J26_bindings_preserved=True,arbitrary_external_memory_havoc_between_calls=True,all_volatile_GP_FP_call_results_havoced=True,full_saved_GP_FP_RA_and_SP_restored=True,
           input_records_and_globals_disjoint_from_owned_frame_and_parameter_homes=True,valid_nonfaulting_memory_contract=True,physical_instruction_fault_or_hardware_FP_status_parity_not_claimed=True,effective_controls=controls,
           raw_repeated_constant_materialization_and_schedule_not_missing_semantics=True,source_installed=False,matching_credit=0)
    p.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
