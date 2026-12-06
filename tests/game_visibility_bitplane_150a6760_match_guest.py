"""Extend finite decoder checks to signed cursor extremes and hardware shift masking."""
from tools.tests.game_visibility_bitplane_150a6760_match_reference import *

def main():
    original=struct.unpack('>62I',(O/'original-target.bin').read_bytes())
    raw=bound_blob(*payload(O/'candidate-v2-defined-widths-owner.o',FN),g.S)
    programs={'original':original,'defined-widths':raw}
    coverage=set();traces={n:0 for n in programs};rows=cases()
    for case in rows:
        memory,args,_=g.fixture(case);expected,events=reference(memory,args)
        for name,words in programs.items():
            q=g.machine(words,memory,args)
            assert g.public(q.memory)==g.public(expected),(name,case)
            assert q.r[16:24]==q.before[16:24]and q.r[26:]==q.before[26:],(name,case,'saved-state')
            traces[name]+=g.accesses(q)!=events
            if name=='original':coverage|={(pc-g.ENTRY)//4 for pc in q.visits if g.ENTRY<=pc<g.ENTRY+248}
    assert coverage==set(range(62))and traces['original']==0
    for plane in(-2147483648,-1,0,31,32,63,2147483647):
        memory={};g.put(memory,g.S['D_800BE5D0'],0)
        for name,words in programs.items():
            q=g.machine(words,memory,(plane,))
            assert g.public(q.memory)==memory and g.accesses(q)==[('R',g.S['D_800BE5D0'],4,0)],(name,plane)
    row=dict(passed=True,cases_per_stream=len(rows),executions=len(rows)*2+14,programs=list(programs),signed_remaining_values=[-32768,-1,0,1,7,8,31,32,32767],plane_backing_values=[0,1,7,11,15,31,32,63],public_bytes_equal=True,original_access_trace_equal=True,raw_access_trace_differences=traces['defined-widths'],saved_GPRs_SP_RA_preserved=True,original_words_covered=62,null_stream_extreme_plane_cases=14,source_installed=False,matching_credit=0,limits='Finite allocated non-overlapping objects and bounded trees/lists; backing plane values do not prove production domain, unrestricted aliases, fault, hardware or gameplay behavior.')
    (O/'guest-progress-v3.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
