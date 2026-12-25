"""Actual original 42-word argument window connected to each complete root stream."""
from tools.tests.game_crossing_effect_150e5fd0_match_guest import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
WINDOW=0x150e6ccc;END=0x150e6d74;CALLER=0x150e6b84
def pin():
    rom=(R/'conker/conker.us.bin').read_bytes()
    if INSTALLED:assert hashlib.sha256(rom).hexdigest() == 'f2ce85ad021adccf773bc62f847b4818bca5227bfdd5d14433231f8c663fd382'
    else:assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    whole=rom[0x114034:0x1142e4];assert len(whole)==688
    dst=O/'original-caller-v15.bin'
    if dst.exists():assert dst.read_bytes()==whole
    else:dst.write_bytes(whole)
    return struct.unpack('>42I',whole[WINDOW-CALLER:END-CALLER])
class Caller(Machine):
    def __init__(self,w,c,body):
        self.root_initial=None;self.root_arguments=None;self.caller_ops=[]
        super().__init__(body,c,entry=WINDOW,arguments=(0,),connected=dict(zip(range(ENTRY,ENTRY+608,4),w)))
        self.r[16]=OTHER+128;self.r[17]=0xffffffff;self.r[18]=OTHER;self.r[19]=OWNER+128;self.r[20]=17;self.r[21]=OWNER;self.r[2]=37
        for i,v in((20,BITS(.5)),(22,BITS(.25)),(28,BITS(2.)),(30,BITS(.5))):self.f[i]=v
        for off,v,n in((0x38,c.speed,4),(0x3e,23,2),(0x3c,32760,2),(0x40,c.trace,1)):put(self.memory,OTHER+128+off,v,n)
        self.memory[OWNER+128+12]=c.channel&255;self.memory[OWNER+128+1]=c.context&255
        self.code[END]=0;self.code=WindowCode(self.code,self);self.code.ends=(END,)
    def record_call(self,t):
        if t==ENTRY:
            self.root_arguments=tuple(map(U,self.arguments(11)));self.root_initial=dict(self.memory);self.caller_ops=self.fp_operations[:];self.fp_operations=[];return
        super().record_call(t)
def main():
    dest=O/'caller-v15.json';assert not dest.exists();body=pin();assert body[-2]==0x0d4397f4 and body[-1]==0xafae0028
    assert json.loads((O/'preparation-v3.json').read_bytes())['census']==dict(JAL=['0x11421c'],tail_J=[],pointer_literal=[])
    rows=[Case(trace=t,hit=hit,success=s,mutation=e,connected=mode,rm=rm,phase=phase,seed=i)for i,(t,hit,s,e,mode,rm,phase)in enumerate(itertools.product((0,1),(0,1),(0,1),(0,15),(0,31),range(4),(0,8)))];seen=set()
    for c in rows:
        ms=[]
        for w in streams():
            m=Caller(w,c,body)
            try:m.run()
            except WindowBoundary:pass
            else:raise AssertionError('Missing caller window boundary')
            a=m.root_arguments;assert a==(OWNER,OTHER,c.speed,BITS(50.5),BITS(88.5),c.channel&255,c.context&255,c.trace&255,(0xffffffff%17)+170,(37%24)+32760,0xffffffff),a
            cc=replace(c,width=a[3],height=a[4],channel=a[5],context=a[6],trace=a[7],subtype=a[8],lifetime=a[9],callback=a[10]);r=Reference(m.root_initial,cc).run()
            assert observation(m)==(public(r.m,c),r.calls,r.snaps,r.ops,r.csr,r.value)
            assert m.r[29]==STACK+c.phase;ms.append(m);seen|=set(m.visits)
        assert ms[0].memory==ms[1].memory and ms[0].trace==ms[1].trace and observation(ms[0])==observation(ms[1]);assert state(ms[0])==state(ms[2])
    unreachable={WINDOW+4*i for i,w in enumerate(body)if w>>26==0 and w&63==13};assert len(unreachable)==2
    assert set(range(WINDOW,END,4))-seen==unreachable,(set(range(WINDOW,END,4))-seen)
    row=dict(passed=True,actual_caller='func_150E6B84',complete_original_caller_words=172,connected_argument_window_words=42,caller_window_words_visited=40,unreachable_divisor_traps_static_only=2,cases=len(rows),executions=len(rows)*3,all11_arguments_and_delay_slot_checked=True,root_pointer_return_ignored_at_continuation=True,full_caller_outside_window_not_claimed=True,current_caller_is_unconverted_stub=not INSTALLED,no_caller_source_change=True,source_installed=INSTALLED,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
