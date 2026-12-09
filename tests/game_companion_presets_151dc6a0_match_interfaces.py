"""Record actual SDK objects and observed original argument-home widths."""
from tools.experiments.game_companion_presets_151dc6a0_match import *
import re
def incoming_reads(blob):
    words=struct.unpack('>'+str(len(blob)//4)+'I',blob);first=words[0]
    frame=65536-(first&65535) if first>>16==0x27bd and first&0x8000 else 0
    result=[]
    for i,w in enumerate(words):
        op,base=w>>26,w>>21&31;offset=((w&65535)^32768)-32768
        if base!=29 or op not in (32,33,35,36,37,49) or offset<frame:continue
        relative=offset-frame;result.append(dict(instruction=i,argument=relative//4,byte=relative%4,
            kind={32:'s8',33:'s16',35:'word',36:'u8',37:'u16',49:'f32'}[op]))
    return frame,result
def main():
    dest=O/'interfaces-v21.json';assert not dest.exists()
    for name in ('guest-v15','native-v17','callers-v18','final-source-v20','objects-v19'):
        assert json.loads(((ARTIFACTS if name=='final-source-v20' else O)/(name+'.json')).read_bytes())['passed']
    selected=(O/'candidate-v20.c').read_text()
    assert 'void func_151DC6A0(vertex *position, u8 group, s32 context)' in selected
    assert 's32 func_151DC6A0' not in selected
    assert 'void func_15150178(void *, void *, s32, u8, s32);' in selected
    provider=(B/'conker/src/game/generated_17CAF0.c').read_text()
    assert 'void func_15150178(void *descriptor, void *payload, s32 context, u8 channel, s32 extra)' in provider
    headers=(B/'conker/include/functions.h').read_text()
    assert re.search(r's32\s+func_150ADA20\(void\)',headers) and re.search(r'f32\s+func_150ADA68\(void\)',headers)
    observed={}
    for name in ('func_15103254','func_15150178','func_151D3F14','func_15182670'):
        frame,reads=incoming_reads((O/(name+'-original-v13.bin')).read_bytes());observed[name]=dict(frame=frame,incoming_reads=reads)
    required={
        'func_15103254':{(0,'s16'),(1,'u8'),(2,'f32'),(3,'word'),(4,'u8'),(5,'u8'),(6,'word')},
        'func_151D3F14':{(0,'word'),(1,'u8'),(2,'word')},
        'func_15182670':{(0,'u8'),(1,'u8'),(2,'u8'),(3,'u8'),(4,'s16'),(5,'u8'),(6,'u8'),(7,'word')}}
    for name,needs in required.items():
        actual={(r['argument'],r['kind']) for r in observed[name]['incoming_reads']}
        assert needs<=actual,(name,needs-actual,observed[name])
    native=json.loads((O/'native-v17.json').read_bytes());assert native['actual_descriptor_bytes']==72 and native['actual_SDK32_vertex_bytes']==12
    report=dict(passed=True,actual_target_interface='void (vertex *, u8, s32)',actual_caller='func_151DC8BC',
        original_argument_width_reads=observed,integer_and_float_RNG_declarations_match_existing_header=True,
        provider_returns_unused_except_RNG=True,existing_C_provider_signature_compatible=True,
        actual_SDK32_vertex_bytes=12,descriptor_bytes=72,descriptor_payload_offset=8,
        all_65_initialized_bytes_and_seven_unused_padding_bytes_qualified=True,
        original_constructor_and_actual_C_caller_bodies_fixed=True,
        provider_15150178_still_unmatched_ABI_only_placeholder=True,provider_additional_matching_credit=0,
        no_shared_header_Make_profile_or_provider_source_change=True,
        full_transitive_provider_or_hardware_acceptance_claimed=False,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
