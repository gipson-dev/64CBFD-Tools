"""Actual SDK widths and strict four-argument plane-solver redeclarations."""
from tools.experiments.game_plane_slope_solver_1510e388_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import os
def main():
    dest=O/'owner-sdk-v18.json';assert not dest.exists()and json.loads((O/'selection-v9.json').read_bytes())['passed']
    body=definition((O/'candidate-v9.c').read_text(),FN);proto='s32 '+FN+'(void *, void *, f32 *, f32 *);\n'
    pins=['sizeof(void*)==4','sizeof(s16)==2','(s16)0x8000==-32768','sizeof(s32)==4','(s32)0x80000000u<0','sizeof(u32)==4','sizeof(f32)==4','sizeof(s16[3])==6']
    prefix='#include <ultra64.h>\n'+''.join('void SDK_pin_%d(void){switch(0){case 0:case ((%s)?1:0):break;}}\n'%(i,s)for i,s in enumerate(pins))+proto
    assert body.count('void *indirectVertices')==body.count('void *packedVertices')==body.count('f32 *first')==body.count('f32 *second')==1
    cases={'positive':prefix+body}
    for label,a,b in [('return_unsigned','s32 '+FN,'u32 '+FN),('return_64','s32 '+FN,'s64 '+FN),('return_float','s32 '+FN,'f32 '+FN),('indirect_integer','void *indirectVertices','u32 indirectVertices'),('indirect_halfword_pointer','void *indirectVertices','s16 *indirectVertices'),('packed_integer','void *packedVertices','u32 packedVertices'),('packed_halfword_pointer','void *packedVertices','s16 *packedVertices'),('first_integer_output','f32 *first','s32 *first'),('first_double_output','f32 *first','f64 *first'),('second_integer_output','f32 *second','s32 *second'),('second_double_output','f32 *second','f64 *second')]:
        assert body.count(a)==1;cases[label]=prefix+body.replace(a,b,1)
    for i,pin in enumerate(pins):cases['wrong_SDK_pin_%d'%i]=cases['positive'].replace('case (('+pin+')?1:0)','case (!(('+pin+'))?1:0)',1)
    cc=json.loads((O/'candidate-v9-commands.json').read_bytes())['executed_raw_stages'][0];rows=[]
    for compiler,cwd in(('IDO',C),('native',R)):
        for label,text in cases.items():
            p=O/('abi-v18-'+compiler+'-'+label+'.c');obj=p.with_suffix('.o');assert not p.exists();p.write_bytes((text.rstrip()+'\n').encode())
            if compiler=='IDO':
                args=list(cc);args[-1]=Path(os.path.relpath(p,C)).as_posix();args[args.index('-o')+1]=Path(os.path.relpath(obj,C)).as_posix()
            else:args=native_command('-O2')+['-c','-o',str(obj),str(p)]
            q=subprocess.run(args,cwd=cwd,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert(q.returncode==0)==(label=='positive'),(compiler,label,q.returncode,(q.stdout+q.stderr)[-5000:])
            if label=='positive':assert not(q.stdout or q.stderr),(compiler,q.stdout+q.stderr)
            rows.append(dict(compiler=compiler,label=label,exit=q.returncode,source_SHA256=sha(p),diagnostics_SHA256=sha(p.with_suffix('.log'))))
    row=dict(passed=True,SDK_pins=len(pins),effective_IDO_native_rejects=2*(len(cases)-1),proper_root_API='s32(void*,void*,f32*,f32*)',actual_full_root_body_compiled_with_real_SDK=True,strict_existing_caller_compatible_redeclaration=True,positive_compiles_have_no_diagnostics=True,source_SHA256=sha(O/'candidate-v9.c'),compiles=rows,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
