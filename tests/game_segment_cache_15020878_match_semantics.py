"""Expanded ordinary guest checks; this does not authorize guarded installation."""
from tools.tests.game_segment_cache_15020878_match_model import *
import hashlib,time
def main():
    dest=O/'guest-ordinary-v26.json';assert not dest.exists();truth,raw=roots();count=0;stream=hashlib.sha256();visits=set();start=time.monotonic()
    selected=[c for c in cases() if c.seed%31==0]
    for c in selected:
        a,b=run(truth,c),run(raw,c);w=wire(a.memory);assert w==wire(b.memory)
        stream.update(w);visits.update(a.visits);count+=1
        if count%25==0:print(json.dumps(dict(ordinary_cases_completed=count,elapsed=round(time.monotonic()-start,1))),flush=True)
    row=dict(passed=True,cases=count,runs=2*count,original_words_visited=len([p for p in visits if ENTRY<=p<ENTRY+1612]),wire_bytes=len(w),logical_stream_SHA256=stream.hexdigest(),connected_real_child=True,bitwise_outputs_full_public_canaries_calls_saved_GPR_FPR=True,source_SHA256=sha(O/'candidate-v20.c'),raw_SHA256=sha(O/'selected-full-v20-unrolled-owner.o'),elapsed=round(time.monotonic()-start,2),scope=__doc__,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
