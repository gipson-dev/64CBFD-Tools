"""Whole constructor stream, packet byte coverage and lifetime-scoped homes."""
from tools.tests.game_owner_ray_150efec8_match_selection import *
def written(words,start,end):
    out=set()
    for i,w in enumerate(words):
        op,rs=w>>26,w>>21&31
        if not 16<=i<122 or rs!=29 or op not in(40,41,43,57):continue
        n={40:1,41:2,43:4,57:4}[op];at=w&65535
        out|={p-start for p in range(at,at+n) if start<=p<end}
    return out
def prove(a,b):
    out,_,sites=transfer(a,{});assert out==b
    assert len(a)==len(b)==137 and a[0]==b[0]==0x27bdff08 and a[134]==b[134]==0x27bd00f8
    assert [i for i,w in enumerate(a) if w>>26==3 or w>>26==0 and w&63==9]==[14,122,129]
    assert all(a[i]==b[i] for i in(14,122,123,124,125,126,128,129,132,133,134,135,136))
    assert written(a,0x8c,0xf8)==set(range(0x5a))
    # Incoming GP homes overlap only the original's unspecified/overwritten source tail.
    assert written(b,0x98,0x104)==set(range(0x5a))
    assert written(a,0x34,0x8c)==written(b,0x40,0x98)==set(range(0x4c))-{6,7}
    assert a[93]==0x27a4008c and b[93]==0x27a40098 and a[94]==b[94]==0x2405006c
    assert a[127]==0x27a500ec and b[127]==0x27a50034
    assert a[126]==b[126]==0x24440170 and a[128]==b[128]==0x2406000c
    # Result spill lifetime begins only after the factory has consumed the source.
    assert a[130:132]==(0xafa20030,0x8fa30030) and b[130:132]==(0xafa200f4,0x8fa300f4)
    return True
def main():
    dest=O/'transfer-v19.json';assert not dest.exists();raw=payload(RAW,FN);truth=payload(ORIGINAL,FN);layouts=[]
    for delta in(0,0x7ff0,0x8000,0xfff0,0x10004):layouts.append({n:(v+delta)&0xffffffff for n,v in SYMBOLS.items()})
    for n in('D_8008FD00','D_800A1830','D_800A1834'):
        s=dict(SYMBOLS);s[n]=(s[n]+0x8004)&0xffffffff;layouts.append(s)
    controls=0
    for j,s in enumerate(layouts):
        a=tuple(bound_blob(*raw,s));b=tuple(bound_blob(*truth,s));assert prove(a,b)
        if j==0:
            for i in range(137):
                bad=list(a);bad[i]^=1
                try:prove(tuple(bad),b)
                except AssertionError:controls+=1
                else:raise AssertionError(('Ineffective stream control',i))
    report=dict(passed=True,complete_stream_words=137,frame=248,symbol_layouts=len(layouts),effective_single_word_controls=controls,
        initialized_source_bytes=90,initialized_descriptor_bytes=74,all_calls_CFG_and_nonstack_words_identical=True,
        identical_constant_field_store_permutations=True,source_copy_extent=108,descriptor_copy_extent=88,raw_owner_link_in_source_tail_lives_until_final_copy=True,source_tail_last_12_bytes_overwritten_by_owner_link=True,
        result_spill_reuses_dead_original_source_padding=True,uninitialized_source_padding_not_portable_byte_values=True,
        raw_precise_fault_and_arbitrary_private_byte_equivalence_claimed=False,guest_native_and_actual_factory_pending=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
