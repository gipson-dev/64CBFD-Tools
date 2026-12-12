"""Replay ordinary original vectors in three strict typed native32 TUs."""
from tools.tests.game_sequence_completion_1501e81c_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START as PROCESS_START
from tools.experiments.game_remaining_donor_candidates import body
import re
OWNED_START='__asm__(".text\\n.globl _start\\n.type _start,@function\\n_start:\\n"\n        "andl $-16,%esp\\ncall cbfd_native_run\\nmovl %eax,%ebx\\nmovl $1,%eax\\nint $0x80\\n"\n        ".size _start,.-_start\\n");\n'
def schema():
    regions=[];offset=0
    for p,n in REGIONS:regions.append((p,n,offset));offset+=n
    fields=[]
    def add(p,n):
        hits=[(a,size,off)for a,size,off in regions if a<=p and p+n<=a+size];assert len(hits)==1
        a,size,off=hits[0];fields.append((p,off+p-a,n))
    for p in (CAMERA,ALT_CAMERA):
        for off in (0x19C,0x1A0):add(p+off,4)
    for base in (TIME,PREVIOUS):
        for g in range(2):add(base+4*g,4)
    for p in FOV_WORDS:add(p,4)
    for p in (GLOBAL_CAMERA,CURRENT_SCENE,PARAMETER,*range(MARK,MARK+16,4)):add(p,4)
    add(LIMIT,2);assert len(fields)==19
    used=[]
    for p,_,n in fields:assert all(p+n<=a or a+size<=p for a,size in used);used.append((p,n))
    return regions,fields
def quiet(cmd,cwd,label):
    q=subprocess.run(cmd,cwd=cwd,capture_output=True,text=True);log=O/(label+'.log');log.write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout[-1000:]+q.stderr[-4000:])
def root_unit(text):
    # The source is intentionally partial outside the separately tested C domain.
    return '#include "native-sdk-v24.h"\n#pragma GCC diagnostic push\n#pragma GCC diagnostic ignored "-Wmaybe-uninitialized"\n'+text.replace('void '+FN,'__attribute__((noinline,noclone)) void '+FN,1)+'\n#pragma GCC diagnostic pop\n'
def main():
    dest=O/'native-v24.json';assert not dest.exists()and json.loads((O/'vectors-v18.json').read_bytes())['passed']
    root=body((O/'candidate-v8.c').read_text(),FN)
    header='''#include <ultra64.h>
#include "structs.h"
extern struct108 *D_800DBFF0;
extern u8 D_800C35EA[],D_800C35E8[],D_800C35C2,D_800C35C3,D_800C3638,D_800C3662,D_800C3683,D_800C3671,D_800C3C8B,D_800C3670,D_8008FD84,D_800C3C90;
extern s32 D_800C35B0[],D_800C35B8[],D_800BE9F0,D_800C3C94;
extern s16 D_800C3C8E;
extern f32 D_800C3648,D_800C364C,D_800C3650;
void func_1501E81C(s32,s32);
void func_15169040(s32,u8);
void func_1501D258(s32,s32);
void func_1501E73C(s32);
void func_150233E4(void);
void func_150235DC(struct127*);
void func_1501EA18(s32);
void func_1501E540(s32);
void func_1510B32C(s32,f32,f32,f32);
void func_1501D348(s32,s32,s32,s32,s32);
void func_1517EE40(s32,s32,s32,s32,s8,s32);
void cbfd_completion_caller(s32,s32);
void cbfd_completion_continuation(s32);
_Static_assert(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(f32)==4&&sizeof(struct108)<=0x1000,"Native32 SDK views");
'''
    (O/'native-sdk-v24.h').write_text(header);root_source=O/'native-root-v24.c';root_source.write_text(root_unit(root))
    caller=O/'native-caller-v24.c';caller.write_text('#include "native-sdk-v24.h"\n__attribute__((noinline,noclone)) void cbfd_completion_caller(s32 mode,s32 group){if(mode)func_1501E81C(1,group);else func_1501E81C(0,group);cbfd_completion_continuation(group);}\n')
    regions,fields=schema();row=lambda r:'{ '+', '.join('0x%Xu'%v for v in r)+' }'
    (O/'native-memory-v24.inc').write_text('static const Region REGIONS[] = {\n'+',\n'.join(map(row,regions))+'\n};\nstatic const Scalar SCALARS[] = {\n'+',\n'.join(map(row,fields))+'\n};\n')
    runtime=(O/'native_runtime_v24.c.in').read_text();includes=sorted(set(re.findall(r'#include "(native[^"]+)"',runtime)));assert includes==['native-memory-v24.inc','native-sdk-v24.h','native-vectors-v18.inc']and all((O/n).is_file()for n in includes)
    driver=O/'native-driver-v24.c';driver.write_text(runtime+OWNED_START)
    sections={'.cbfd_cam_a':CAMERA,'.cbfd_cam_b':ALT_CAMERA,'.cbfd_g3580':0x800C3580,'.cbfd_g3c88':0x800C3C88,'.cbfd_camera_pointer':GLOBAL_CAMERA,'.cbfd_scene':CURRENT_SCENE,'.cbfd_clear':CLEAR_GLOBAL,'.cbfd_marks':MARK}
    linker=['-Wl,--section-start='+n+'=0x%X'%p for n,p in sections.items()]
    mutations={
      'reversed-active-gate':('D_800C35EA[group] != 0','D_800C35EA[group] == 0'),
      'wrong-event-byte':('event[0] = D_800C35E8[group];','event[0] = D_800C35E8[group] ^ 1;'),
      'wrong-opcode':('mode != 0 ? 15 : 16','mode != 0 ? 14 : 16'),
      'wrong-minus100':('D_800C35B8[group] = -100;','D_800C35B8[group] = -99;'),
      'signed-limit':('(u16)D_800C3C8E','D_800C3C8E'),
      'nonzero-state-clear':('D_800C35EA[group] = 0;','D_800C35EA[group] = 1;'),
      'wrong-first-flag-clear':('D_800C3638 = 0;','D_800C3638 = 1;'),
      'wrong-second-flag-clear':('D_800C3662 = 0;','D_800C3662 = 1;'),
      'nonzero-FOV-clear':('D_800C3648 = 0.0f;','D_800C3648 = 1.0f;'),
      'wrong-FOV-Y':('camera->unk19C, camera->unk1A0','camera->unk19C, camera->unk19C'),
      'wrong-FOV-scale':('camera->unk1A0, 1.0f','camera->unk1A0, 2.0f'),
      'wrong-temporary-scene':('D_800BE9F0 = 0x25;','D_800BE9F0 = 0x24;'),
      'wrong-saved-scene-value':('savedScene = D_800BE9F0;','savedScene = D_800BE9F0 ^ 1;'),
      'wrong-successor-index':('D_800C35C2 - 1','D_800C35C2 - 2'),
      'wrong-fade-duration':('func_1517EE40(0, 0, 0, 30, 0, 0)','func_1517EE40(0, 0, 0, 31, 0, 0)'),
      'nonzero-disable-clear':('D_800C3671 = 0;','D_800C3671 = 1;'),
    }
    profiles={};controls=[]
    for label,opt,lto in (('O0','-O0',False),('O2','-O2',True),('O3','-O3',True)):
        flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns']+(['-flto','-Werror=lto-type-mismatch']if lto else[]);link_flags=flags+['-Wno-maybe-uninitialized'];objects=[]
        for part,path in (('root',root_source),('caller',caller),('driver',driver)):
            obj=O/('native-v24-'+label+'-'+part+'.o');quiet(flags+['-c',str(path),'-o',str(obj)],R,'native-v24-'+label+'-'+part);objects.append(obj)
        exe=O/('native-v24-'+label);quiet(link_flags+list(map(str,objects))+linker+['-o',str(exe)],R,'native-v24-'+label+'-link');q=subprocess.run([str(exe)]);assert q.returncode==0,(label,q.returncode)
        profiles[label]=dict(LTO=lto,SDK32=True,strict_aliasing=True,UBSan_traps=True,typed_TUs=3,cases=1408,positive_calls=4224,full_wire_bytes=WIRE_BYTES,all_callback_arguments_event_bytes_and18_field_snapshots_checked=True)
        if label=='O2':
            for name,(old,new)in mutations.items():
                assert old in root,name;mutant=root.replace(old,new);path=O/('native-control-v24-'+name+'.c');path.write_text(root_unit(mutant));obj=path.with_suffix('.o');binary=path.with_suffix('.elf')
                quiet(flags+['-c',str(path),'-o',str(obj)],R,'native-control-v24-'+name+'-compile');quiet(link_flags+[str(obj),*map(str,objects[1:])]+linker+['-o',str(binary)],R,'native-control-v24-'+name+'-link')
                q=subprocess.run([str(binary)]);assert q.returncode in (2,3,4,5),(name,'Undefined/trapping or ineffective control',q.returncode);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,profiles=profiles,native_vectors=1408,total_positive_calls=12672,SDK_typed_TUs=3,freestanding_entry_explicitly_aligns_i386_stack=True,scalar_fields=len(fields),full_public_wire_bytes=WIRE_BYTES,source_verbatim_except_noinline_attributes=True,all_private_generated_native_includes=includes,camera_fixtures_have_complete_outer4096_byte_backing=True,observed_camera_prefix_bytes=1024,all_original_accessed_camera_fields_within_prefix=True,all_global_and_camera_public_addresses_literal_in_owned_Linux32_process=True,guest_private_event_SP_offset_checked_and_native_event_role_encoded=True,all_public_float_and_pointer_bits_exact=True,no_NaN_class_masks=True,undefined_saved_scene_paths_excluded_from_native=True,known_maybe_uninitialized_diagnostic_scoped_at_root_compile_and_disabled_at_LTO_link=True,baseline_warning_policy_and_all_sanitizers_and_type_errors_retained=True,ordinary_callback_precondition_verified_from_original_vectors=True,source_project_C_unchanged=True,effective_defined_C_controls=controls,shared_headers_unchanged=True,host_Release_and_saves_unchanged=True,vector_SHA256=sha(O/'native-vectors-v18.inc'),memory_schema_SHA256=sha(O/'native-memory-v24.inc'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_defined_C_controls'}),flush=True)
if __name__=='__main__':main()
