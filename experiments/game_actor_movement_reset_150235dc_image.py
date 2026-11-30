from tools.experiments import game_actor_movement_reset_150235dc_packet as target_packet
"""Predict every ELF byte using only the original slot and target extent."""
import json,struct
from tools.experiments import game_actor_movement_reset_150235dc_compile as m
from tools.tests.test_game_one_shot_timer_match import symbol_rows
from tools.check_game_data_layout import audit_layout
from tools.pad_generated_object import read_c_string
def main():
 target_packet.prepare()
 before=(m.B/'conker/build/conker.us.elf').read_bytes();expected=bytearray(before);after=(m.O/'proposed-image.elf').read_bytes()
 h=struct.unpack_from('>16sHHIIIIIHHHHHH',before);headers=[struct.unpack_from('>10I',before,h[6]+i*h[11])for i in range(h[12])];game=headers[5];assert game[3]==0x15000000
 expected[game[4]+0x235DC:game[4]+0x2378C]=(m.O/'original-slot.bin').read_bytes();rows=[r for r in symbol_rows(before)if r[1]==m.FN];assert len(rows)==1;at,_,f,_=rows[0];assert f[1]==0x150235DC and f[2]==12;struct.pack_into('>I',expected,at+8,432)
 # GNU's finite adjacent rotation of two pre-existing global names is derived
 # from old symbol/string bytes, including any suffix st_name references.
 allrows=list(symbol_rows(before));window=allrows[7897:7899];names=['D_80096A1C','D_8009FE1C'];assert[r[1]for r in window]==names
 shstr=headers[h[13]];strings=before[shstr[4]:shstr[4]+shstr[5]];tables={read_c_string(strings,x[0]):x for x in headers};st=tables['.strtab'];start=window[0][2][0];width=11;old=b''.join(n.encode()+b'\0'for n in names);assert before[st[4]+start:st[4]+start+22]==old
 expected[st[4]+start:st[4]+start+22]=old[11:]+old[:11];rewritten=[]
 for at,name,f,_ in allrows:
  if start<=f[0]<start+22:struct.pack_into('>I',expected,at,f[0]+11 if f[0]<start+11 else f[0]-11);rewritten.append(name)
 records=[bytes(expected[r[0]:r[0]+16])for r in window]
 for row,data in zip(window,records[::-1]):expected[row[0]:row[0]+16]=data
 assert bytes(expected)==after==(m.O/'reference-image.elf').read_bytes(),'Every ELF byte, zero exclusions'
 out=m.O/'replay-strict-predicted-image.elf';out.write_bytes(expected);data=audit_layout(out,m.C);assert data['exact']
 code=sum(a!=b for a,b in zip(before[game[4]:game[4]+game[5]],after[game[4]:game[4]+game[5]]));changes=sum(a!=b for a,b in zip(before,after));q=dict(whole_image_exclusions=0,all_ELF_bytes_reconstructed=True,independent_original_ASM_image_equal=True,ELF_growth_bytes=0,target_slot_bytes=432,target_body_words=108,alignment_words=0,changed_bytes=changes,target_code_changed_bytes=code,explicit_metadata_changed_bytes=changes-code,only_extent_update=[m.FN,12,432],explicit_symbol_string_rotation=names,rewritten_string_references=rewritten,all_other_loaded_bytes_and_definitions_unchanged=True,protected_data=data,predicted_ELF_sha256=m.sha(out),source_installed=target_packet.installed(),matching_credit=0)
 (m.O/'replay-private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
