"""Compile the verbatim defined C body in three SDK32 TUs and replay MIPS vectors."""
from tools.tests.game_coordinate_window_1501ffe8_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import body
import re
OWNED_START='__asm__(".text\\n.globl _start\\n.type _start,@function\\n_start:\\n"\n        "andl $-16,%esp\\ncall cbfd_native_run\\nmovl %eax,%ebx\\nmovl $1,%eax\\nint $0x80\\n"\n        ".size _start,.-_start\\n");\n'
def quiet(cmd,label):
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);log=O/(label+'.log');log.write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout[-1000:]+q.stderr[-4000:])
def unit(root):return '#include "native-sdk-v24.h"\n'+root.replace('s32 '+FN,'__attribute__((noinline,noclone)) s32 '+FN,1)+'\n'
def main():
    dest=O/'native-v24.json';assert not dest.exists()and json.loads((O/'vectors-v22.json').read_bytes())['passed']
    text=(O/'candidate-v12c.c').read_text();root=body(text,FN);defs=re.findall(r'typedef struct\s*\{[^}]*\}\s*SequenceFrameKey49D30;',text);assert len(defs)==1
    header='#include <ultra64.h>\n#include "structs.h"\n'+defs[0]+'''
s32 func_1501FFE8(f32(*)[3],u8*,s32,s32);
s32 cbfd_coordinate_caller(f32(*)[3],u8*,s32,s32,s32);
void cbfd_coordinate_continue(s32,f32(*)[3],u8*);
_Static_assert(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(s16)==2&&sizeof(f32)==4&&sizeof(SequenceFrameKey49D30)==8,"SDK32 coordinate views");
'''
    (O/'native-sdk-v24.h').write_text(header);root_source=O/'native-root-v24.c';root_source.write_text(unit(root))
    caller=O/'native-caller-v24.c';caller.write_text('''#include "native-sdk-v24.h"
__attribute__((noinline,noclone)) s32 cbfd_coordinate_caller(f32(*matrix)[3],u8*keys,s32 frame,s32 count,s32 indirect){
    s32 result;s32(*selected)(f32(*)[3],u8*,s32,s32)=func_1501FFE8;
    if(indirect)result=selected(matrix,keys,frame,count);else result=func_1501FFE8(matrix,keys,frame,count);
    cbfd_coordinate_continue(result,matrix,keys);return result;
}
''')
    runtime=(O/'native_runtime_v24.c.in').read_text();includes=sorted(set(re.findall(r'#include "(native[^"]+)"',runtime)));assert includes==['native-sdk-v24.h','native-vectors-v22.inc']and all((O/n).is_file()for n in includes)
    driver=O/'native-driver-v24.c';driver.write_text(runtime+OWNED_START)
    mutations={
        'previous-key':('previous = frame - 1','previous = frame - 2'),
        'default-flags':('flags = 6','flags = 4'),
        'leading-length':('length = 3','length = 2'),
        'first-destination':('destination = 0','destination = 1'),
        'upper-comparison':('frame + 2 < count','frame + 2 <= count'),
        'upper-frame':('frame + 2 < count','frame + 1 < count'),
        'unsigned-X':('= ((SequenceFrameKey49D30 *)keys)[current].x;','= (u16)((SequenceFrameKey49D30 *)keys)[current].x;'),
        'Y-axis':('((SequenceFrameKey49D30 *)keys)[current].y','((SequenceFrameKey49D30 *)keys)[current].x'),
        'Z-axis':('((SequenceFrameKey49D30 *)keys)[current].z','((SequenceFrameKey49D30 *)keys)[current].y'),
        'first-endpoint':('matrix[0][0] = matrix[1][0];','matrix[0][0] = matrix[2][0];'),
        'last-endpoint':('matrix[3][2] = matrix[2][2];','matrix[3][2] = matrix[1][2];'),
        'copy-step':('current++, destination++','current += 2, destination++'),
        'return-flags':('return flags;','return flags + 1;'),
    }
    profiles={};controls=[]
    for label,opt,lto in(('O0','-O0',False),('O2','-O2',True),('O3','-O3',True)):
        flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns']+(['-flto','-Werror=lto-type-mismatch']if lto else[])
        objects=[]
        for part,path in(('root',root_source),('caller',caller),('driver',driver)):
            obj=O/('native-v24-'+label+'-'+part+'.o');quiet(flags+['-c',str(path),'-o',str(obj)],'native-v24-'+label+'-'+part);objects.append(obj)
        exe=O/('native-v24-'+label);quiet(flags+list(map(str,objects))+['-o',str(exe)],'native-v24-'+label+'-link')
        q=subprocess.run([str(exe)],capture_output=True);(O/('native-v24-'+label+'-run.txt')).write_text(json.dumps(dict(exit=q.returncode,stdout=q.stdout.hex(),stderr=q.stderr.hex()))+'\n');assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.returncode)
        profiles[label]=dict(LTO=lto,SDK32=True,strict_aliasing=True,UBSan_traps=True,typed_TUs=3,cases=288,positive_calls=864,full_wire_bytes=WIRE_BYTES,all_key_halfwords_and_matrix_bits_exact=True)
        print(json.dumps(dict(stage='native_profile_passed',profile=label,cases=288,calls=864)),flush=True)
        if label=='O2':
            for name,(old,new)in mutations.items():
                assert old in root,name;path=O/('native-control-v24-'+name+'.c');path.write_text(unit(root.replace(old,new)));obj=path.with_suffix('.o');binary=path.with_suffix('.elf')
                quiet(flags+['-c',str(path),'-o',str(obj)],'native-control-v24-'+name+'-compile');quiet(flags+[str(obj),*map(str,objects[1:])]+['-o',str(binary)],'native-control-v24-'+name+'-link')
                q=subprocess.run([str(binary)],capture_output=True);assert q.returncode in(4,5)and not(q.stdout or q.stderr),(name,'ineffective or undefined control',q.returncode);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,profiles=profiles,native_vectors=288,total_positive_calls=2592,SDK_typed_TUs=3,public_wire_bytes=864,scalar_codec_fields=408,all_generated_includes=includes,source_verbatim_except_noinline_noclone=True,all_bits_literal_no_NaN_or_pointer_masks=True,no_global_or_private_guest_addresses_encoded_as_native_pointers=True,whole_key_array_unchanged_and_eight_output_rows_checked=True,guard_words_before_and_after_arrays_checked=True,freestanding_entry_explicitly_aligns_i386_stack=True,all_sanitizers_and_LTO_type_errors_retained=True,effective_defined_C_controls=controls,vector_SHA256=sha(O/'native-vectors-v22.inc'),shared_headers_and_host_Release_unchanged=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_defined_C_controls'}),flush=True)
if __name__=='__main__':main()
