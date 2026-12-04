"""The actual parent case and both complete original void(s32) table bridges."""
import itertools,json,struct
from tools.tests import game_actor_corner_burst_1506e0ec_execution as e
from tools.experiments import game_actor_corner_burst_1506e0ec_match as p
from tools.tests.game_actor_corner_burst_1506e0ec_programs import streams,ENTRY,MATRIX,BURST,PARTICLES
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENT,BYTE,WORD,TABLE,SELECT,COMMAND=0x1506de84,0x1507b884,0x15071d38,0x80086150,0x800d1580,0x800d1890
def words(name):
    blob=(p.O/('original-'+name+'.bin')).read_bytes();return list(struct.unpack('>'+str(len(blob)//4)+'I',blob))
def main():
    e.prepare();before=(p.B/'conker/build/conker.us.elf').read_bytes();table=before[elf_slot_offset(before,0x80099d54,56):][:56];targets=struct.unpack('>14I',table);indices=[i for i,va in enumerate(targets)if va==0x1506e068];assert len(indices)==1;subtype=indices[0]
    at=elf_slot_offset(before,TABLE+249*4,4);assert struct.unpack_from('>I',before,at)[0]==PARENT
    (p.O/'parent-jump-table.bin').write_bytes(table);parent,byte,word=words('parent'),words('byte-bridge'),words('word-bridge');programs=streams();count=0;visited=set()
    for route in('parent','byte','word'):
        entry,root=(PARENT,parent)if route=='parent'else(BYTE,byte)if route=='byte'else(WORD,word)
        for connected,gate,rm,effect,neg in itertools.product((False,True),(0,1),range(4),(0,3,15),(False,True)):
            case=e.Case(connected=connected,gate=gate,fcsr=rm,effects=effect,pattern=2,seed=1,neg_clear=neg);initial=e.fixture(case)
            e.put(initial,TABLE+249*4,PARENT);e.put(initial,SELECT,249 if route=='word'else subtype);initial[COMMAND]=249;initial.update({0x80099d54+i:v for i,v in enumerate(table)});machines=[]
            for leaf in programs:
                code=dict(zip(range(ENTRY,ENTRY+4*len(leaf),4),leaf));code.update(zip(range(PARENT,PARENT+616,4),parent));machine=e.Oracle(root,case,memory=initial,entry=entry,connected=code,arguments=(0xa5f10273,)).run();machines.append(machine)
                if route=='word':want=dict(public=e.public(initial,case),calls=[],observations=[],fcsr=rm)
                else:
                    want=e.reference(initial,case,e.STACK-40-(32 if route=='byte'else 0))
                    if route=='byte':e.put(want['public'],e.SLOT,e.read(initial,e.SLOT));want['public'][e.PAGE]=initial[e.PAGE]
                assert e.public(machine.memory,case)==want['public'],(route,case,'public')
                assert machine.call_observations==want['observations']and machine.fcsr==want['fcsr'],(route,case,'observations/FCSR')
                assert [item for item in machine.calls if item[0]in(MATRIX,BURST,PARTICLES)]==want['calls'],(route,case,'formal calls')
                visited|=machine.visits
            assert e.state(machines[0])==e.state(machines[1])==e.state(machines[2]),(route,case,'return state')
            assert machines[0].memory==machines[1].memory==machines[2].memory and machines[0].trace==machines[2].trace;count+=1
    assert 0x1506e068 in visited and 0x1507b8c4 in visited and 0x15071d60 in visited
    record=dict(cases=count,executions=3*count,parent_subtype=subtype,parent_words=154,byte_bridge_words=28,word_bridge_words=16,complete_original_parent_case_and_both_dispatchers_executed=True,current_void_s32_table_contract=True,table_slot=249,word_selected_249_exits_parent_range_gate=True,physical_V0_F0_forwarding_without_explicit_result_consumption=True,no_bridge_source_or_matching_credit_change=True,full_return_states_public_RAM_callbacks_context_and_normalized_traces_equal=True,all14_parent_cases_or_all_computed_routes_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'caller-qualification.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record),flush=True)
if __name__=='__main__':main()
