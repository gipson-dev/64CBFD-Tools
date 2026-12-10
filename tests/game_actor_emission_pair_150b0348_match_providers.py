"""Connect both original effect providers and memcpy, keeping leaf services bounded."""
from tools.tests.game_actor_emission_pair_150b0348_match_guest import *
from tools.tests.game_animation_timeline_oracle import floating
import itertools
INTEGER=0x150ada20;FLOAT=0x150ada68;SINE=0x151423d8;HEADING=0x15143794
ALLOCATE=0x15130280;MODEL=0x15132a4c;COPY=0x10022ec0
HEAP1=0x50000;HEAP2=0x70000
class Connected(Machine):
    def __init__(self,root,c,helpers,failmode):
        super().__init__(root,c);self.failmode=failmode;self.allocations=[];self.models=[];self.copies=[];self.headings=[]
        self.random=(0,1,0xffffffff,0x80000000,0x7fffffff,4)[c.sample]
        self.random_float=(0,0x80000000,0x3e800000,0x3f000000,0x3f400000,0x3f7fffff)[c.sample]
        for address,words in helpers.items():self.code.update(dict(zip(range(address,address+4*len(words),4),words)))
        for base in(HEAP1,HEAP2):self.memory.update({base+i:(i*13+c.sample*29+90)&255 for i in range(0x6000)})
        self.initial=dict(self.memory)
    def execute(self,word):
        if word>>26==17 and word>>21&31==16 and word&63==7:
            self.dispatched_word=word;self.f[word>>6&31]=self.f[word>>11&31]^0x80000000;self.r[0]=0;return
        super().execute(word)
    def record_call(self,target):
        if target in(EMISSION,BURST):return Machine.record_call(self,target)
        counts={INTEGER:0,FLOAT:0,SINE:1,HEADING:4,ALLOCATE:6,MODEL:6,COPY:3}
        assert target in counts,hex(target);a=tuple(self.arguments(counts[target]));self.calls.append((target,a));self.events.append(('CALL',target,a))
        if target==ALLOCATE:
            assert a[1:]==(1,0,4,self.c.flags&255,U(self.c.context))
            assert read(self.memory,a[0])==0x200005
        elif target==MODEL:
            assert a[1:]==(3,255,0,self.c.flags&255,U(self.c.context))
            index=self.random%5;scale=fp(read(self.memory,SYMBOLS['D_8009F7A4']+4*index),
                fp(read(self.memory,SYMBOLS['D_8009F7F8']),fp(self.random_float,read(self.memory,SYMBOLS['D_8009F7FC']),'mul'),'add'),'mul')
            assert read(self.memory,a[0]+8)==read(self.memory,a[0]+12)==scale
            assert read(self.memory,a[0]+0x56,2)==(read(self.memory,SYMBOLS['D_8009F790']+4*index)&65535)
            self.models.append(a)
        elif target==COPY:
            assert a[2]==4;self.copies.append((a,bytes(self.memory[a[1]+i]for i in range(4))))
    def hook(self,target):
        a=self.calls[-1][1];integer=0;flt=None
        if target==INTEGER:integer=self.random
        elif target==FLOAT:flt=self.random_float
        elif target==SINE:
            assert a[0]<256;flt=bits((a[0]/256.)*0.5)
        elif target==HEADING:
            assert -32768<=((a[0]^0x80000000)-0x80000000)<=32767
            assert -32768<=((a[1]^0x80000000)-0x80000000)<=32767
            values=(a[2],bits(0.),bits(0.))
            for i,v in enumerate(values):put(self.memory,a[3]+4*i,v)
            self.headings.append((a,values))
        elif target==ALLOCATE:
            index=len(self.allocations);success=self.failmode==0 or(self.failmode==2 and index%2==0)
            integer=HEAP1+0x100*index if success else 0;self.allocations.append(integer)
        elif target==MODEL:integer=HEAP2+0x100*(len(self.models)-1)
        else:raise AssertionError(('Unexpected bounded service',hex(target)))
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=integer
        if flt is not None:self.f[0]=flt
    def verify_connected(self):
        v=reference(self.initial,self.c)
        assert [(t,a)for t,a in self.calls if t in(EMISSION,BURST)]==v['calls']
        assert self.emissions==[v['emission']]and self.bursts==[v['burst']]and self.tables==[v['tables']]
        assert len(self.allocations)==10+self.random%8 and len(self.models)==36+self.random%11
        assert len(self.headings)==2*len(self.models)
        successful=[p for p in self.allocations if p];assert len(self.copies)==len(successful)
        for (args,data),address in zip(self.copies,successful):
            assert args[0]==address+0xa8 and data==v['emission'][104:108]
            assert bytes(self.memory[address+0xa8+i]for i in range(4))==data
        assert all(self.r[r]==self.before[r]for r in(*range(16,24),28,29,30))and self.f[20:]==self.before_f[20:]
        return self
def fullstate(m):return state(m),m.allocations,m.models,m.copies,m.headings
def main():
    dest=O/'providers-v16.json';assert not dest.exists();helpers={}
    for address,name,size in((EMISSION,'func_15153634',224),(BURST,'func_15152190',228)):
        blob=(O/'inventory-v3'/(name+'.bin')).read_bytes();assert len(blob)==size*4;helpers[address]=struct.unpack('>'+str(size)+'I',blob)
    assert sha(C/'conker.us.bin')==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    with (C/'conker.us.bin').open('rb')as f:f.seek(0x22ec0);blob=f.read(44)
    p=O/'original-memcpy-v16.bin';assert not p.exists();p.write_bytes(blob);helpers[COPY]=struct.unpack('>11I',blob)
    count=0;seen=set();allocations=models=copies=0
    for sample,flags,phase,fail in itertools.product(range(6),(0,255),(0,8),range(3)):
        c=Case(flags,0xa5c3e187,sample,0,phase);ms=[Connected(w,c,helpers,fail).run().verify_connected()for w in streams()]
        assert fullstate(ms[0])==fullstate(ms[1])==fullstate(ms[2])and ms[0].trace==ms[2].trace
        seen.update(ms[0].visits);count+=1;allocations+=len(ms[0].allocations)*3;models+=len(ms[0].models)*3;copies+=len(ms[0].copies)*3
    visited={hex(a):sum(a+4*i in seen for i in range(len(words)))for a,words in helpers.items()}
    assert visited[hex(COPY)]==11
    result=dict(passed=True,cases=count,executions=count*3,actual_first_allocator_entries=allocations,actual_model_factory_entries=models,actual_memcpy_entries=copies,
        original_provider_words_visited=visited,original_raw_normalized_complete_connected_states_equal=True,original_normalized_access_traces_equal=True,
        actual224_word_emission_and228_word_burst_and11_word_copy_connected=True,
        both_provider_call_interfaces_count_ranges_tables_scale_and_success_only_payload_copy_checked=True,
        first_provider_retained_GLOBAL_ASM_and_second_zero_return_C_placeholder_unchanged_uncredited=True,
        RNG_sine_heading_allocator_and_model_services_explicitly_bounded=True,
        full_parent_hardware_gameplay_FCSR_and_portable_fault_behavior_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
