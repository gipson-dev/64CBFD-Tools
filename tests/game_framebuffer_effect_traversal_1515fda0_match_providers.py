"""Connect both original transition queries on finite single-precision inputs."""
from tools.tests.game_framebuffer_effect_traversal_1515fda0_match_guest import *
ACTIVE=0x800dddc0;ELAPSED=0x800dddb0;DURATION=0x800dde28;MODE=0x800dddac;VALUE=0x800dddc8
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000

def query_result(active,elapsed,duration,mode):
    if active&255:return active&255
    if duration:
        p=S(U(elapsed*255));p=(abs(p)//duration)*(-1 if p<0 else 1)
        if p>255:p=255
    else:p=255
    return U(255-p)if mode==0 else U(p)

def main():
    assert not(O/'providers-progress-v29.json').exists();original,raw=streams();n=0;coverage=set()
    Q0_WORDS=struct.unpack('>14I',(O/'original-v27-func_15181CC8.bin').read_bytes())
    Q1_WORDS=struct.unpack('>43I',(O/'original-v27-func_1517EF00.bin').read_bytes())
    CONNECTED=dict(zip(range(QUERY0,QUERY0+56,4),Q0_WORDS));CONNECTED.update(zip(range(QUERY1,QUERY1+172,4),Q1_WORDS))
    for value in(0,0x80000000,0x3f800000,0xbf800000,1,0x7f7fffff):
        for active in(0,1,255,0xffffffff):
            for elapsed in(0,1,255,0x7fffffff):
                for duration in(0,1,256):
                    for mode in(0,1,255):
                        n+=1;c=Case(8,0,n%4,1 if value&0x7fffffff==0 else 0,query_result(active,elapsed,duration,mode),2,0,0,n%5,8*(n%2),n)
                        initial=fixture(c);initial.update({0x800ddda0+i:0xa5 for i in range(160)})
                        for at,v in ((ELAPSED,elapsed),(DURATION,duration),(VALUE,value)):put(initial,at,v)
                        initial[ACTIVE]=active&255
                        initial[MODE]=mode
                        want,calls=reference(initial,c);machines=[]
                        for words in(original,raw):
                            m=Machine(words,c,memory=initial,connected=CONNECTED).run()
                            assert external(m.memory,c)==external(want,c)and m.calls==calls,('connected provider reference',c)
                            assert m.r[16:24]==m.before[16:24]and m.r[26:]==m.before[26:]
                            machines.append(m)
                        a,b=machines;assert(a.memory,a.calls,a.f,a.hi,a.lo,a.condition,a.fcsr)==(b.memory,b.calls,b.f,b.hi,b.lo,b.condition,b.fcsr)
                        compare_public_trace(a,b,b);coverage|=a.visits
    report=dict(passed=True,cases=n,executions=2*n,original_query_words_connected=[14,43],original_query_words_executed=[len(set(range(QUERY0,QUERY0+56,4))&coverage),len(set(range(QUERY1,QUERY1+172,4))&coverage)],finite_comparison_values_including_both_zero_signs_and_smallest_subnormal=True,signed_wrapped_scaled_progress_and_mode_gates=True,all_RAM_calls_FPR_HILO_condition_and_FCSR_equal=True,NaN_exception_or_hardware_acceptance_claimed=False,callback_implementations='opaque ABI models',source_installed=False,matching_credit=0)
    (O/'providers-progress-v29.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)

if __name__=='__main__':main()
