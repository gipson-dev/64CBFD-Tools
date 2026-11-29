"""Fresh actual installed ELF/model checks, with unmodified receipts distinguished."""
from pathlib import Path
from tools.experiments import game_direction_sample_grid_150124a0_packet as target_packet
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_direction_sample_grid_150124a0_reference as g
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def main():
 target_packet.prepare()
 b=(R/'conker/build/conker.us.elf').read_bytes();p=elf_slot_offset(b,g.ENTRY,640);w=list(struct.unpack_from('>157I',b,p));assert w==g.streams()[0]and b[p+628:p+640]==bytes(12)
 assert g.bound_blob(*g.payload(R/'conker/build/src/game_3F820.c.o','func_150124A0'),g.SYMBOLS)==w
 count=0
 for c in g.corpus():g.check(w,c);count+=1
 q=dict(actual_installed_ELF_and_object_equal_original=True,executions=count,literal_157_body_words_and_3_alignment_words=True,ELF_SHA256=hashlib.sha256(b).hexdigest(),source_installed=True,matching_credit=0)
 (O/'installed-execution.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
