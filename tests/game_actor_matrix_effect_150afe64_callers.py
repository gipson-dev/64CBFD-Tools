"""Both complete original parent cases and both original table dispatchers."""
import itertools,json,struct
from tools.tests import game_actor_matrix_effect_150afe64_execution as e
from tools.experiments import game_actor_matrix_effect_150afe64_match as p
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENT,BYTE,WORD,TABLE,SELECT,COMMAND=0x1506de84,0x1507b884,0x15071d38,0x80086150,0x800d1580,0x800d1890
def words(name):
    blob=(p.O/('original-'+name+'.bin')).read_bytes();return list(struct.unpack('>'+str(len(blob)//4)+'I',blob))
def main():
    e.prepare();before=(p.B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(before,0x80099d54,56);table=before[at:at+56];targets=struct.unpack('>14I',table);subtypes=[targets.index(t)for t in(0x1506e078,0x1506e088)];assert subtypes==[9,10];assert struct.unpack_from('>I',before,elf_slot_offset(before,TABLE+249*4,4))[0]==PARENT
    (p.O/'parent-jump-table.bin').write_bytes(table);parent,byte,word=words('parent'),words('byte-bridge'),words('word-bridge');programs=e.streams();count=0;visited=set()
    for route in('parent','byte','word'):
        entry,root=(PARENT,parent)if route=='parent'else(BYTE,byte)if route=='byte'else(WORD,word)
        for connected,gate,rm,effect,selector in itertools.product((False,True),(0,1),range(4),(0,3,15),(0,1)):
            case=e.Case(connected=connected,gate=gate,fcsr=rm,effects=effect,pattern=2,seed=1,selector=selector);initial=e.fixture(case);e.put(initial,TABLE+249*4,PARENT);e.put(initial,SELECT,249 if route=='word'else subtypes[selector]);initial[COMMAND]=249;initial.update({0x80099d54+i:v for i,v in enumerate(table)});machines=[]
            for leaf in programs:
                code=dict(zip(range(e.ENTRY,e.ENTRY+4*len(leaf),4),leaf));code.update(zip(range(PARENT,PARENT+616,4),parent));machine=e.Oracle(root,case,memory=initial,entry=entry,connected=code,arguments=(0xa5f10273,)).run();machines.append(machine)
                if route=='word':want=dict(public=e.public(initial,case),calls=[],observations=[],fcsr=rm)
                else:
                    want=e.reference(initial,case,e.STACK-40-(32 if route=='byte'else 0))
                    if route=='byte':e.put(want['public'],e.SLOT,e.read(initial,e.SLOT));want['public'][e.PAGE]=initial[e.PAGE]
                assert e.public(machine.memory,case)==want['public']and machine.call_observations==want['observations']and machine.fcsr==want['fcsr'],(route,case,'state');assert[item for item in machine.calls if item[0]in(e.MATRIX,e.FACTORY,e.ATTACHED)]==want['calls'];visited|=machine.visits
            assert e.state(machines[0])==e.state(machines[1])and machines[0].memory==machines[1].memory and machines[0].trace==machines[1].trace;count+=1
    assert all(t in visited for t in(0x1506e078,0x1506e088,0x1507b8c4,0x15071d60));record=dict(cases=count,executions=count*2,parent_subtypes=subtypes,parent_words=154,byte_bridge_words=28,word_bridge_words=16,both_actual_selector_zero_and_one_sites_executed=True,current_void_s32_table_contract=True,table_slot=249,word_selected_249_exits_parent_range_gate=True,physical_V0_F0_forwarding_without_explicit_result_consumption=True,full_return_states_public_RAM_context_and_literal_traces_equal=True,all14_parent_cases_and_all_computed_routes_not_claimed=True,source_installed=False,matching_credit=0);(p.O/'caller-qualification.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record),flush=True)
if __name__=='__main__':main()
