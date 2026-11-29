"""Fresh actual installed leaf executions; all untouched bodies are image-audited."""
from pathlib import Path
from tools.experiments import game_vertex_color_collector_15012c84_packet as target_packet
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_vertex_color_collector_15012c84_reference as g
from tools.experiments.game_vertex_color_collector_15012c84_programs import *
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def main():
    target_packet.prepare()
    b=(R/'conker/build/conker.us.elf').read_bytes();p=elf_slot_offset(b,ENTRY,596);w=list(struct.unpack_from('>149I',b,p));assert w==streams()[0]
    assert bound_blob(*payload(R/'conker/build/src/game/generated_3FC60.c.o',FN),SYMBOLS)==w
    count=0
    for c in g.cases():g.check(w,c);count+=1
    q=dict(actual_installed_ELF_and_object_equal_original=True,executions=count,literal_149_words=True,ELF_SHA256=hashlib.sha256(b).hexdigest(),source_installed=True,matching_credit=0)
    (O/'installed-execution.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
