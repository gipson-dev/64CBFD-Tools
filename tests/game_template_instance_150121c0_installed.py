"""Fresh executions of the actual installed ELF and object against the model."""
from pathlib import Path
from tools.experiments import game_template_instance_150121c0_packet as target_packet
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_template_instance_150121c0_reference as g
from tools.experiments.game_template_instance_150121c0_programs import *
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def main():
    target_packet.prepare()
    b=(R/'conker/build/conker.us.elf').read_bytes();p=elf_slot_offset(b,ENTRY,432);words=list(struct.unpack_from('>105I',b,p));truth=streams()[0]
    assert words==truth and b[p+420:p+432]==bytes(12)
    assert bound_blob(*payload(R/'conker/build/src/game_3F670.c.o',FN),SYMBOLS)==truth
    count=0
    for c in g.cases():g.check(words,c);count+=1
    q=dict(actual_installed_ELF_and_object_equal_original=True,executions=count,all_descriptor_bytes_and_saved_state_checked=True,ELF_SHA256=hashlib.sha256(b).hexdigest(),source_installed=True,matching_credit=0)
    (O/'installed-execution.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
