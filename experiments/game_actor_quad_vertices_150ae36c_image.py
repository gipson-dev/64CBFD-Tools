from tools.experiments import game_actor_quad_vertices_150ae36c_packet as target_packet
"""Reconstruct every ELF byte from the old image, original slot and one extent."""
import json,struct
from tools.experiments import game_actor_quad_vertices_150ae36c_compile as m
from tools.tests.test_game_one_shot_timer_match import symbol_rows
from tools.check_game_data_layout import audit_layout
O=m.O;B=m.B
def main():
    target_packet.prepare()
    before=(B/'conker/build/conker.us.elf').read_bytes();after=(O/'proposed-image.elf').read_bytes();reference=(O/'reference-image.elf').read_bytes();expected=bytearray(before)
    h=struct.unpack_from('>16sHHIIIIIHHHHHH',before);headers=[struct.unpack_from('>10I',before,h[6]+i*h[11])for i in range(h[12])];game=headers[5];assert game[3]==0x15000000
    expected[game[4]+0xae36c:game[4]+0xae5b0]=(O/'original-slot.bin').read_bytes();rows=[r for r in symbol_rows(before)if r[1]==m.FN];assert len(rows)==1;offset,name,fields,_=rows[0];assert fields[1]==0x150ae36c and fields[2]==12;struct.pack_into('>I',expected,offset+8,576)
    assert bytes(expected)==after==reference,'Strict whole ELF comparison, no exclusions'
    out=O/'replay-strict-predicted-image.elf';out.write_bytes(expected);protected=audit_layout(out,m.C);assert protected['exact']
    changes=sum(a!=b for a,b in zip(before,after));code=sum(a!=b for a,b in zip(before[game[4]:game[4]+game[5]],after[game[4]:game[4]+game[5]]))
    q=dict(whole_image_exclusions=0,independent_original_ASM_image_equal=True,all_ELF_bytes_reconstructed=True,ELF_growth_bytes=0,target_slot_bytes=580,target_body_words=144,alignment_words=1,changed_bytes=changes,target_code_changed_bytes=code,explicit_extent_metadata_changed_bytes=changes-code,only_extent_update=[m.FN,12,576],symbol_and_string_order_unchanged=True,all_other_loaded_bytes_and_definitions_unchanged=True,protected_data=protected,predicted_ELF_sha256=m.sha(out),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
