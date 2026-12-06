"""Require complete connected FP/GPR/HI/LO returns in addition to the v11 gate."""
from tools.tests.game_timed_palette_overlay_1517f564_match_guest import *

def main():
    assert not(O/'guest-progress-v14.json').exists();assert json.loads((O/'caller-qualification-v14.json').read_bytes())['passed']
    original,raw=streams();n=0
    for c in corpus():
        a,b=[Machine(w,c).run().verify()for w in(original,raw)]
        assert(a.memory,a.trace,a.calls,a.r,a.f,a.fcsr,a.hi,a.lo)==(b.memory,b.trace,b.calls,b.r,b.f,b.fcsr,b.hi,b.lo),('complete connected return',c)
        n+=1
    row=dict(passed=True,cases=n,executions=2*n,full_connected_return_GPR_FPR_HILO_SP_RA_and_memory_identity=True,ordered_accesses_and_calls_equal=True,masked_FCSR_equal=True,no_dead_return_register_exemption=True,source_installed=False,matching_credit=0)
    (O/'guest-progress-v14.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
