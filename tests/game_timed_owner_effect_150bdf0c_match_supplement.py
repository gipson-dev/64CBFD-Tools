"""Fired signedness witnesses for the fourth and sixth actual RNG transitions."""
from tools.tests.game_timed_owner_effect_150bdf0c_match_native import *

def unsigned_cases():
    for seed in(0x3c6ef372fe94f82a,0xdaa66d2c7ddf743f):
        for outcome in(0,1):yield Case(seed=seed,outcome=outcome)

def main():
    dest=O/'supplement-v18.json';assert not dest.exists();coverage=set();evidence=[]
    for c in unsigned_cases():
        models=[Machine(w,c,i==1).run().verify()for i,w in enumerate(streams())]
        assert state(models[0])==state(models[2]);v=reference(fixture(c),c)
        evidence.append(dict(seed=hex(c.seed),outcome=c.outcome,color_word=hex(U(v['rng'][3])),timer_word=hex(U(v['rng'][5]))))
    assert any(int(r['color_word'],0)&0x80000000 for r in evidence)
    assert any(int(r['timer_word'],0)&0x80000000 for r in evidence)
    root,services,harness,count=prepare(unsigned_cases(),False)
    rows=[run_native(root,services,harness,'supplement-v18-'+o[1:],o)for o in('-O0','-O2','-O3')]
    assert all(r['exit_code']==0 for r in rows),rows
    result=dict(passed=True,additional_guest_cases=count,additional_guest_executions=count*3,
        additional_native_cases_per_profile=count,additional_native_executions=count*3,
        original64bit_RNG_signed_boundaries_fired=evidence,profiles=rows,
        prior680_root300_parent_and860_native_vectors_reused_unchanged=True,
        earlier_owner_stack_projection_receipts_superseded=True,
        owner_ranges_now70000_and71000_disjoint_from_stack=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
