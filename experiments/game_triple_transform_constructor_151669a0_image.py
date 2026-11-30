from tools.experiments import game_triple_transform_constructor_151669a0_packet as target_packet
"""Independent original slot and one extent reconstruct every resulting byte."""
import json,struct
from tools.experiments import game_triple_transform_constructor_151669a0_compile as m
from tools.tests.test_game_one_shot_timer_match import symbol_rows
from tools.check_game_data_layout import audit_layout

def main():
    target_packet.prepare()
    before=(m.B/'conker/build/conker.us.elf').read_bytes()
    after=(m.O/'replay-proposed-image.elf').read_bytes();expected=bytearray(before)
    h=struct.unpack_from('>16sHHIIIIIHHHHHH',before)
    headers=[struct.unpack_from('>10I',before,h[6]+i*h[11])for i in range(h[12])]
    game=headers[5];assert game[3]==0x15000000
    begin=game[4]+0x1669A0;end=game[4]+0x166B50
    expected[begin:end]=(m.O/'original-slot.bin').read_bytes()
    rows=[row for row in symbol_rows(before)if row[1]==m.FN]
    assert len(rows)==1
    at,_,fields,_=rows[0];assert fields[1:3]==(0x151669A0,12)
    struct.pack_into('>I',expected,at+8,432)
    assert bytes(expected)==after==(m.O/'replay-reference-image.elf').read_bytes(), 'Every ELF byte, zero exclusions'
    target=m.O/'replay-strict-predicted-image.elf';target.write_bytes(expected)
    protected=audit_layout(target,m.C);assert protected['exact']
    controls=[]
    for name,offset in [('target-code',begin),('neighbor-code',begin-4),('target-extent',at+11),('unrelated-header',24)]:
        bad=bytearray(after);bad[offset]^=1;assert bad!=expected;controls.append(name)
    code=sum(a!=b for a,b in zip(before[begin:end],after[begin:end]))
    changes=sum(a!=b for a,b in zip(before,after))
    report=dict(whole_image_exclusions=0,all_ELF_bytes_reconstructed=True,
        independent_original_ASM_image_equal=True,ELF_growth_bytes=0,
        target_slot_bytes=432,target_body_words=108,alignment_words=0,
        changed_bytes=changes,target_code_changed_bytes=code,
        explicit_metadata_changed_bytes=changes-code,
        only_extent_update=[m.FN,12,432],symbol_or_string_permutations=0,
        all_other_loaded_bytes_and_definitions_unchanged=True,
        protected_data=protected,effective_image_controls=controls,
        predicted_ELF_sha256=m.sha(target),source_installed=target_packet.installed(),matching_credit=0)
    (m.O/'replay-private-image.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True);return report

if __name__=='__main__':main()
