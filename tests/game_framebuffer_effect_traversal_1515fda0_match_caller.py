"""Connect the complete original scheduler caller, with bounded OS contracts."""
from tools.tests.game_framebuffer_effect_traversal_1515fda0_match_guest import *
CALLER=0x10005020;SWAP=0x10024830;SEND=0x10023580
TASKPTR=0x8002ac50;DISABLED=0x8002ac5c;STATE=0x8003a582;TASK=0x71000
def caller_words():return struct.unpack('>32I',(O/'original-v27-func_10005020.bin').read_bytes())

class CallerMachine(Machine):
    def __init__(self,words,c,flags,disabled):
        m=fixture(c)
        for at,n in ((TASKPTR,16),(STATE-2,8),(TASK,96)):
            m.update({at+i:0xa5 for i in range(n)})
        put(m,TASKPTR,TASK);m[DISABLED]=disabled;put(m,TASK+12,flags);put(m,TASK+16,fb(c));put(m,TASK+88,0x72000);put(m,TASK+92,0x73000)
        connected=dict(zip(range(ENTRY,ENTRY+4*len(words),4),words))
        self.initial=dict(m);self.enabled=bool(flags&64)and not disabled
        super().__init__(caller_words(),c,entry=CALLER,memory=m,connected=connected)
    def record_call(self,t):
        if t not in(ENTRY,SWAP,SEND):return super().record_call(t)
        a=tuple(map(U,self.arguments(3 if t==SEND else 1)));self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        if t not in(SWAP,SEND):return super().hook(t)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0x12345678
    def verify(self):
        m=dict(self.initial);m[STATE]=0
        if self.enabled:
            want,calls=reference(m,self.c);calls=[(ENTRY,(fb(self.c),)),*calls,(SWAP,(fb(self.c),)),(SEND,(0x72000,0x73000,1))]
        else:want,calls=m,[(SEND,(0x72000,0x73000,1))]
        assert external(want,self.c)==external(self.memory,self.c),('caller memory',self.c)
        assert self.calls==calls,('caller calls',self.c,self.calls,calls)
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]
        return self

def main():
    assert not(O/'caller-progress-v28.json').exists();original,raw=streams();n=0;coverage=set()
    for flags in(0,1,64,65,0xffffffff):
        for disabled in(0,1,255):
            for pattern in range(5):
                for mutation in range(8):
                    n+=1;c=Case(8,0,0,1,0,pattern,0,mutation,n%5,8*(n%2),n)
                    a,b=[CallerMachine(w,c,flags,disabled).run().verify()for w in(original,raw)]
                    assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.calls)==(b.memory,b.r,b.f,b.hi,b.lo,b.fcsr,b.calls)
                    coverage|=a.visits
    report=dict(passed=True,cases=n,executions=2*n,original_caller_slot_words=32,caller_executable_words_covered=len({p for p in coverage if CALLER<=p<CALLER+128}),all_return_RAM_GPR_FPR_HILO_FCSR_and_calls_equal=True,swap_gate_flags_and_byte_disable_checked=True,framebuffer_saved_in_real_caller_SP_plus_28=True,OS_functions='Opaque C ABI models, not hardware emulation',source_installed=False,matching_credit=0)
    (O/'caller-progress-v28.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)

if __name__=='__main__':main()
