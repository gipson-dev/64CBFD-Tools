from tools.experiments import game_actor_timed_motion_150e0be0_packet as target_packet
"""Predict every ELF byte using only the original slot and target extent."""
import json,struct
from tools.experiments import game_actor_timed_motion_150e0be0_compile as m
from tools.tests.test_game_one_shot_timer_match import symbol_rows
from tools.check_game_data_layout import audit_layout
def main():
 target_packet.prepare()
 before=(m.B/'conker/build/conker.us.elf').read_bytes();expected=bytearray(before);after=(m.O/'proposed-image.elf').read_bytes()
 h=struct.unpack_from('>16sHHIIIIIHHHHHH',before);headers=[struct.unpack_from('>10I',before,h[6]+i*h[11])for i in range(h[12])];game=headers[5];assert game[3]==0x15000000
 expected[game[4]+0xE0BE0:game[4]+0xE0D90]=(m.O/'original-slot.bin').read_bytes();rows=[r for r in symbol_rows(before)if r[1]==m.FN];assert len(rows)==1;at,_,f,_=rows[0];assert f[1]==0x150E0BE0 and f[2]==12;struct.pack_into('>I',expected,at+8,424)
 assert bytes(expected)==after==(m.O/'reference-image.elf').read_bytes(),'Every ELF byte, zero exclusions'
 out=m.O/'replay-strict-predicted-image.elf';out.write_bytes(expected);data=audit_layout(out,m.C);assert data['exact']
 code=sum(a!=b for a,b in zip(before[game[4]:game[4]+game[5]],after[game[4]:game[4]+game[5]]));changes=sum(a!=b for a,b in zip(before,after));q=dict(whole_image_exclusions=0,all_ELF_bytes_reconstructed=True,independent_original_ASM_image_equal=True,ELF_growth_bytes=0,target_slot_bytes=432,target_body_words=106,alignment_words=2,changed_bytes=changes,target_code_changed_bytes=code,explicit_metadata_changed_bytes=changes-code,only_extent_update=[m.FN,12,424],all_other_loaded_bytes_and_definitions_unchanged=True,protected_data=data,predicted_ELF_sha256=m.sha(out),source_installed=target_packet.installed(),matching_credit=0)
 (m.O/'replay-private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
