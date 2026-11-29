"""Fresh installed ELF executions; preinstall semantic evidence stays immutable."""
from pathlib import Path
from tools.experiments import game_ring_parameter_decay_1515c534_packet as target_packet
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_ring_parameter_decay_1515c534_reference as g
from tools.experiments.game_ring_parameter_decay_1515c534_programs import ENTRY, SYMBOLS
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
def main():
    target_packet.prepare()
    blob=(R/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(blob,ENTRY,448);words=struct.unpack_from('>112I',blob,at);truth=struct.unpack('>112I',(O/'original-function.bin').read_bytes())
    assert words==truth and tuple(bound_blob(*payload(R/'conker/build/src/game_1897A0.c.o','func_1515C534'),SYMBOLS))==truth
    count=0
    for c in g.cases():
        a,b=g.check(truth,c),g.check(words,c);assert g.literal(a)==g.literal(b);count+=1
    controls=[]
    for name,index,word,c in [('wrong-zero-result',108,0x24020001,g.Case(callback=0,result=0)),('limit-store-offset',39,truth[39]^1,g.Case())]:
        wrong=list(words);wrong[index]=word;m=g.Oracle(wrong,c).run();q=g.reference(m.initial,c)
        assert (g.public(m.memory),m.r[2])!=(q['public'],q['result']);controls.append(dict(control=name,complete_execution=True,rejected=True))
    q=dict(installed_target_words=112,cases_per_stream=count,streams=2,executions=count*2,actual_production_ELF_and_object_equal_original=True,independent_model_complete_memory_ABI_FP_result_checked=True,
      effective_controls=controls,ELF_sha256=hashlib.sha256(blob).hexdigest(),source_installed=True,matching_credit=0)
    (O/'installed-execution.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
