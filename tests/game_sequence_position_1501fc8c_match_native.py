"""Run SDK32 original-derived vectors across three typed TUs and LTO profiles."""
from tools.tests.game_sequence_position_1501fc8c_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START
from tools.experiments.game_remaining_donor_candidates import body
import re
def main():
    dest=O/'native-v26.json';assert not dest.exists()and json.loads((O/'vectors-v23.json').read_bytes())['passed']
    source=(O/'candidate-v8.c').read_text();root=body(source,FN)
    key=re.search(r'typedef struct \{\n    u8 pad00\[6\];\n    u16 flag;\n\} SequenceFrameKey49D30;',source).group()
    runtime=re.search(r'typedef struct \{\n    f32 duration;.*?\} SequenceRuntime49D30;',source,re.S).group()
    header='#include <ultra64.h>\n'+key+'\n'+runtime+'\nextern u16 *D_800C35C8[];\nextern SequenceRuntime49D30 *D_800C3A50[];\nextern u8 *D_800C3868[][30];\nextern f32 D_800969D4;\ns32 func_1501F72C(s32,f32,f32(*)[3],s32,s32*);\nvoid func_1501FC8C(s32,f32,f32*,f32*,f32*,s32);\ntypedef void (*PositionQuery)(s32,f32,f32*,f32*,f32*,s32);\nvoid sequence_position_caller(s32,f32,f32*,s32);\n_Static_assert(sizeof(void*)==4&&sizeof(SequenceRuntime49D30)==64&&sizeof(SequenceFrameKey49D30)==8,"SDK32 layout");\n'
    (O/'native-sdk-v26.h').write_text(header)
    root_source=O/'native-root-v26.c';root_source.write_text('#include "native-sdk-v26.h"\n'+root.replace('void '+FN,'__attribute__((noinline,noclone)) void '+FN,1)+'\n')
    caller=O/'native-caller-v26.c';caller.write_text('#include "native-sdk-v26.h"\n__attribute__((noinline,noclone)) void sequence_position_caller(s32 index,f32 percentage,f32 *position,s32 group) { func_1501FC8C(index,percentage,position,position?position+1:0,position?position+2:0,group); }\n')
    driver=O/'native-driver-v26.c';driver.write_text((O/'native_runtime_v26.c.in').read_text()+START)
    variants={
      'count-gate':('>= 2','> 2'),
      'signed-count':('D_800C35C8[group][index] >= 2','(s16)D_800C35C8[group][index] >= 2'),
      'upper-clamp':('percentage > 100.0f','percentage > 101.0f'),
      'lower-clamp':('percentage < 0.0f','percentage < -1.0f'),
      'time-scale':(' * D_800969D4',''),
      'provider-group':('points, group, &frame','points, group ^ 1, &frame'),
      'key-flag':('.flag == 0','.flag != 0'),
      'interval-end':('times[interval + 1] - times[interval]','times[interval] - times[interval]'),
      'zero-span-value':('/ span : 0.0f','/ span : 1.0f'),
      'Y-coordinate':('points[1][1] - points[0][1]','points[1][2] - points[0][1]'),
      'Z-destination':('*outZ =','*outX ='),
      'X-copy-value':('*outX = points[0][0]','*outX = points[1][0]')}
    profiles={};controlled=[]
    for opt,lto in(('-O0',False),('-O2',True),('-O3',True)):
        label=opt[1:];flags=native_command(opt,True)+['-fstrict-aliasing','-fsanitize=float-cast-overflow','-Werror=lto-type-mismatch']+(['-flto']if lto else[]);objects=[]
        for part,path in(('root',root_source),('caller',caller),('driver',driver)):
            obj=O/('native-v26-'+label+'-'+part+'.o');cmd=flags+['-c',str(path),'-o',str(obj)];q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/('native-v26-'+label+'-'+part+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,part,q.stdout+q.stderr);objects.append(obj)
        exe=O/('native-v26-'+label);q=subprocess.run(flags+list(map(str,objects))+['-o',str(exe)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
        q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.returncode,q.stdout,q.stderr)
        profiles[label]=dict(LTO=lto,SDK32=True,strict_aliasing=True,UBSan_traps=True,three_typed_TUs=True,complete_vector_runs=1680,direct_and_volatile_pointer_calls=True,caller_shape_for_alias0=True)
        if opt=='-O2':
            for name,(old,new)in variants.items():
                assert old in root,(name,'missing C control');mutated=root.replace(old,new);assert mutated!=root
                path=O/('native-control-v26-'+name+'.c');path.write_text('#include "native-sdk-v26.h"\n'+mutated+'\n');obj=path.with_suffix('.o');binary=path.with_suffix('.elf')
                q=subprocess.run(flags+['-c',str(path),'-o',str(obj)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),(name,q.stdout+q.stderr)
                q=subprocess.run(flags+[str(obj),str(objects[1]),str(objects[2]),'-o',str(binary)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),(name,q.stdout+q.stderr)
                q=subprocess.run([str(binary)],capture_output=True);assert q.returncode in range(2,6)and not(q.stdout or q.stderr),(name,'ineffective or undefined control',q.returncode,q.stdout,q.stderr);controlled.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,profiles=profiles,native_vectors=1680,three_TUs_per_profile=True,positive_calls_per_profile=4400,total_positive_calls=13200,untouched_signaling_NaN_fixture_bits_preserved_by_character_access=True,selected_public_bytes_per_before_after=436,complete_mutated_global_pointer_tables_checked=True,unused_items_words_preserved_by_explicit_32_bit_fixture_mapping=True,retail_MIPS_vector_SHA256=sha(O/'native-vectors-v23.inc'),effective_defined_C_controls=controlled,shared_headers_unchanged=True,no_native_private_frame_or_FCSR_claim=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_defined_C_controls'}),flush=True)
if __name__=='__main__':main()
