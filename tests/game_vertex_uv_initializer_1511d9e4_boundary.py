"""Effective controls for actual provider ingress and complete caller liveness."""
from pathlib import Path
import json,struct,sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd())]
from tools.experiments import game_vertex_uv_initializer_1511d9e4_match as p
from tools.tests.game_vertex_uv_initializer_1511d9e4_static import CFG,SAVED
def main():
    demands=json.loads((p.O/'provider-and-caller-demands-v23.json').read_bytes());math={int(v['entry'],0):v for n,v in demands['UV_nested_math'].items()if n in('sinf','cosf')}
    uv=list(struct.unpack('>250I',(p.O/'original-UV-helper-func_15094AB8.bin').read_bytes()));assert(uv[2]>>16)&31==7
    uv[2]=(uv[2]&~(31<<16))|(8<<16);bad=CFG(uv,0x15094AB8).incoming_summary(math);assert 8 in bad['reads']
    root=list(struct.unpack('>127I',(p.O/'original-dispatcher-func_15113E54.bin').read_bytes()));site=(0x15113EE8-0x15113E54)//4;root[site+2]=(2<<21)|(30<<11)|37
    cfg=CFG(root,0x15113E54);live,_=cfg.liveness({None:dict(reads=sorted(SAVED|{4,31}),writes=[])});assert 2 in live[('i',site+2)]
    row=dict(passed=True,effective_boundary_controls=['UV-helper-read-of-incoming-T0','caller-read-of-volatile-V0-after-child'],actual_provider_entry_control_detected=True,actual_complete_caller_control_detected=True,source_installed=False,matching_credit=0)
    path=p.O/'boundary-controls-v25.json';assert not path.exists();path.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
