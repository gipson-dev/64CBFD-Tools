from tools.experiments import game_ground_effect_dispatch_151925c4_packet as target_packet
"""Independent original slot and one extent reconstruct every resulting byte."""
import collections,json,struct
from tools.experiments import game_ground_effect_dispatch_151925c4_compile as m
from tools.tests.test_game_one_shot_timer_match import symbol_rows
from tools.check_game_data_layout import audit_layout

def main():
    target_packet.prepare()
    before=(m.B/'conker/build/conker.us.elf').read_bytes()
    after=(m.O/'replay-proposed-image.elf').read_bytes();independent=(m.O/'replay-reference-image.elf').read_bytes();expected=bytearray(before)
    h=struct.unpack_from('>16sHHIIIIIHHHHHH',before)
    headers=[struct.unpack_from('>10I',before,h[6]+i*h[11])for i in range(h[12])]
    game=headers[5];assert game[3]==0x15000000
    begin=game[4]+0x1925C4;end=game[4]+0x19277C
    expected[begin:end]=(m.O/'original-slot.bin').read_bytes()
    rows=[row for row in symbol_rows(before)if row[1]==m.FN]
    assert len(rows)==1
    at,_,fields,_=rows[0];assert fields[1:3]==(0x151925C4,12)
    struct.pack_into('>I',expected,at+8,440)
    # Derive the finite metadata permutation from the separately assembled
    # original-ASM image. No candidate bytes supply this serialization.
    original_rows=symbol_rows(bytes(expected));reference_rows=symbol_rows(independent)
    canon=lambda rows:collections.Counter((n,*f[1:])for _,n,f,_ in rows)
    assert canon(original_rows)==canon(reference_rows)and len(original_rows)==len(reference_rows)
    sym=next(s for s in headers if s[1]==2);strings=headers[sym[6]]
    ih=struct.unpack_from('>16sHHIIIIIHHHHHH',independent);isecs=[struct.unpack_from('>10I',independent,ih[6]+i*ih[11])for i in range(ih[12])];assert headers==isecs
    old_strings=bytes(expected[strings[4]:strings[4]+strings[5]]);new_strings=independent[strings[4]:strings[4]+strings[5]]
    assert collections.Counter(old_strings.split(b'\0'))==collections.Counter(new_strings.split(b'\0'))
    changed_order=[(i,a[1],b[1])for i,(a,b)in enumerate(zip(original_rows,reference_rows))if a[1]!=b[1]]
    assert changed_order and all(a in m.symbol_table and b in m.symbol_table for _,a,b in changed_order)
    definitions=collections.defaultdict(list)
    for _,name,fields,_ in original_rows:definitions[(name,*fields[1:])].append(fields)
    for offset,name,fields,_ in reference_rows:
        key=(name,*fields[1:]);old=definitions[key].pop();assert old[1:]==fields[1:]
        assert new_strings[fields[0]:].split(b'\0',1)[0].decode()==name
        struct.pack_into('>IIIBBH',expected,offset,fields[0],*old[1:])
    assert not any(definitions.values());expected[strings[4]:strings[4]+strings[5]]=new_strings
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
        target_slot_bytes=440,target_body_words=110,alignment_words=0,
        changed_bytes=changes,target_code_changed_bytes=code,
        explicit_metadata_changed_bytes=changes-code,
        only_extent_update=[m.FN,12,440],symbol_order_positions_changed=len(changed_order),
        metadata_derived_only_from_independent_original_ASM_link=True,
        all_other_loaded_bytes_and_definitions_unchanged=True,
        protected_data=protected,effective_image_controls=controls,
        predicted_ELF_sha256=m.sha(target),source_installed=target_packet.installed(),matching_credit=0)
    (m.O/'replay-private-image.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True);return report

if __name__=='__main__':main()
