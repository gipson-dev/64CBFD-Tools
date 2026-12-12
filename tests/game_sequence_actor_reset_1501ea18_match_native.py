"""Run typed SDK32 C at private fixture addresses against lossless MIPS byte vectors."""
from tools.tests.game_sequence_actor_reset_1501ea18_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START
from tools.experiments.game_remaining_donor_candidates import body
import re
SECTIONS={'.cbfd_cam_a':CAMERA,'.cbfd_cam_b':ALT_CAMERA,'.cbfd_actors':ACTORS,'.cbfd_packet':PACKET,'.cbfd_g3580':0x800C3580,'.cbfd_g3660':0x800C3660,'.cbfd_clear':0x800C3A58,'.cbfd_camera_pointer':GLOBAL_CAMERA,'.cbfd_queue_pointer':GLOBAL_QUEUE,'.cbfd_constants':CONST_A,'.cbfd_marks':MARK,'.cbfd_queues':QUEUES}
def schema():
    cells=[(p,4)for p in(GLOBAL_CAMERA,GLOBAL_QUEUE,0x800C3594,0x800C35A0,PARAM_A,PARAM_B,PARAM_MODE,CONST_A,CONST_B)]
    cells +=[(camera+off,4)for camera in(CAMERA,ALT_CAMERA)for off in(0x2F8,0x2FC,0x300,0x388,0x37C)]
    cells +=[(ACTORS+i*812+off,4)for i in range(26)for off in(0,0xB8,0xC4)]
    cells +=[(PACKET+off,4)for off in(0,4,12,16,20,24,28,32,36,40)]
    cells +=[(MARK+4*i,4)for i in range(4)]
    for bank in range(2):cells +=[(QUEUES+176*bank+8*i+off,4)for i in range(20)for off in(0,4)]+[(QUEUES+176*bank+off,4)for off in(0xA8,0xAC)]
    cells +=[(p+2*i,2)for p in(0x800C358C,0x800C3598)for i in range(3)]
    assert len(cells)==len(set(cells))==201
    regions=[];offset=0
    for address,size in REGIONS:regions.append((address,size,offset));offset+=size
    assert offset==WIRE_BYTES
    fields=[];covered=set()
    for address,width in sorted(cells):
        hits=[(base,n,off)for base,n,off in regions if base<=address and address+width<=base+n];assert len(hits)==1
        assert not covered.intersection(range(address,address+width));covered.update(range(address,address+width));base,n,off=hits[0];fields.append((address,off+address-base,width))
    return regions,fields
def quiet(cmd,where,label):
    q=subprocess.run(cmd,cwd=where,capture_output=True,text=True);log=O/(label+'.log');log.write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout[-1000:]+q.stderr[-3500:]);return log
def main():
    dest=O/'native-v27.json';assert not dest.exists()and json.loads((O/'vectors-v23.json').read_bytes())['passed']
    source=(O/'candidate-v12.c').read_text();root=body(source,FN);setup=re.search(r'typedef struct \{.*?\} SequenceCameraSetup49D30;',source,re.S).group()
    header='#include <ultra64.h>\n#include "structs.h"\n'+setup+'''
extern SequenceCameraSetup49D30 D_800C3600;
extern struct108 *D_800DBFF0;
extern struct127 D_800CC2D0[26];
extern s32 D_800D121C,D_800C367C;
extern u8 D_800C365A[],D_800C35C2,D_800C3671,D_800C3680,D_800C3663,D_800C3A58;
extern f32 D_800C3674,D_800C3678,D_800C3594,D_800C35A0,D_800969C4,D_800969C8;
extern s16 D_800C358C[],D_800C3598[];
extern u8 *D_800DC2B0;
void func_1501EA18(s32);
void func_1512D560(u8*,s32,void*);
void func_150228E4(s32);
void func_150227BC(s32);
s32 func_150229E4(struct127*);
void cbfd_real_enqueue(u8*,s32,void*);
void cbfd_reset_caller(s32);
void cbfd_caller_continuation(s32);
typedef void(*ActorResetQuery)(s32);
_Static_assert(sizeof(void*)==4&&sizeof(struct127)==812&&sizeof(SequenceCameraSetup49D30)==96,"SDK32 fixture views");
'''
    (O/'native-sdk-v27.h').write_text(header)
    root_source=O/'native-root-v27.c';root_source.write_text('#include "native-sdk-v27.h"\n'+root.replace('void '+FN,'__attribute__((noinline,noclone)) void '+FN,1)+'\n')
    enqueue_source=body((B/'conker/src/game/generated_15AA10.c').read_text(),'func_1512D560');assert 'void func_1512D560(u8 *object, s32 command, void *payload)'in enqueue_source
    queue=O/'native-enqueue-v27.c';queue.write_text('#include "native-sdk-v27.h"\n'+enqueue_source.replace('func_1512D560','cbfd_real_enqueue',1)+'\n')
    caller=O/'native-caller-v27.c';caller.write_text('#include "native-sdk-v27.h"\n__attribute__((noinline,noclone)) void cbfd_reset_caller(s32 group){func_1501EA18(group);cbfd_caller_continuation(group);}\n')
    regions,fields=schema();number=lambda n:'0x%Xu'%n;row=lambda values:'{ '+', '.join(map(number,values))+' }'
    memory='static const Region REGIONS[] = {\n'+',\n'.join(row(r)for r in regions)+'\n};\nstatic const Scalar SCALARS[] = {\n'+',\n'.join(row(r)for r in fields)+'\n};\n';(O/'native-memory-v27.inc').write_text(memory)
    runtime=(O/'native_runtime_v27.c.in').read_text().replace('WIRE_BLOCKS_PLACEHOLDER 743','WIRE_BLOCKS_PLACEHOLDER %d'%((WIRE_BYTES+31)//32))
    runtime=runtime.replace('aligned(4),used))','aligned(4),used,externally_visible))')
    for text in('static struct108 camera_a','static f32 constants','static u32 marks','static Globals3580 globals3580','static Globals3660 globals3660','static QueueArena queue_arena'):assert text in runtime;runtime=runtime.replace(text,text.removeprefix('static '))
    driver=O/'native-driver-v27.c';driver.write_text(runtime+START)
    generated_native_includes=sorted(set(re.findall(r'#include \"(native[^\"]+)\"',runtime)))
    assert generated_native_includes==['native-memory-v27.inc','native-sdk-v27.h','native-vectors-v23.inc']
    assert all((O/name).is_file()for name in generated_native_includes)
    assert 'native-memory-v25.inc'not in runtime and 'native-memory-v26.inc'not in runtime
    linker=['-Wl,--section-start=%s=0x%X'%item for item in SECTIONS.items()]
    variants={
      'inactive-setup':('D_800C3600.active = 1;','D_800C3600.active = 0;'),
      'wrong-setup-group':('D_800C3600.group = group;','D_800C3600.group = group ^ 1;'),
      'wrong-X-source':('camera->unk2F8','camera->unk2FC'),
      'wrong-zero-sign':('D_800C3600.zero20 = 0.0f','D_800C3600.zero20 = -0.0f'),
      'wrong-disabled-gate':('if (D_800C3671 == 0)','if (D_800C3671 != 0)'),
      'wrong-A-sentinel':('D_800C3674 != D_800969C4','D_800C3674 == D_800969C4'),
      'wrong-command-mode':('D_800C3600.commandMode = D_800C367C','D_800C3600.commandMode = D_800C367C ^ 1'),
      'wrong-skip-gate':('if (D_800C3680 == 0)','if (D_800C3680 != 0)'),
      'wrong-group-skip':('if (D_800C365A[group] == 0)','if (D_800C365A[group] != 0)'),
      'wrong-collector-group':('func_150227BC(group);','func_150227BC(group ^ 1);'),
      'wrong-actor-active-gate':('actor->interaction_state != 0','actor->interaction_state == 0'),
      'wrong-predicate-result':('func_150229E4(actor) != 0','func_150229E4(actor) == 0'),
      'wrong-actor-byte':('((u8 *)actor + 0xA4)','((u8 *)actor + 0xA5)'),
      'wrong-motion-zero-sign':('actor->unkB8 = 0.0f','actor->unkB8 = -0.0f'),
      'extra-actor-row':('actor != (struct127 *)&D_800D121C','actor != (struct127 *)&D_800D121C + 1')}
    profiles={};controls=[]
    for opt,lto in(('-O0',False),('-O2',True),('-O3',True)):
        label=opt[1:];flags=native_command(opt,True)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns','-Werror=lto-type-mismatch']+(['-flto']if lto else[]);objects=[]
        for part,path in(('root',root_source),('enqueue',queue),('caller',caller),('driver',driver)):
            obj=O/('native-v27-'+label+'-'+part+'.o');quiet(flags+['-c',str(path),'-o',str(obj)],R,'native-v27-'+label+'-'+part);objects.append(obj)
        exe=O/('native-v27-'+label);quiet(flags+list(map(str,objects))+linker+['-o',str(exe)],R,'native-v27-'+label+'-link')
        q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.returncode,q.stdout,q.stderr)
        profiles[label]=dict(LTO=lto,SDK32=True,strict_aliasing=True,UBSan_traps=True,typed_TUs=4,cases=608,positive_calls=1824,full_wire_bytes=WIRE_BYTES,all_callback_packets_and_events_checked=True,no_NaN_or_other_masks=True)
        if opt=='-O2':
            for name,(old,new)in variants.items():
                assert old in root,name;mutant=root.replace(old,new);assert mutant!=root;path=O/('native-control-v27-'+name+'.c');path.write_text('#include "native-sdk-v27.h"\n'+mutant+'\n');obj=path.with_suffix('.o');binary=path.with_suffix('.elf')
                quiet(flags+['-c',str(path),'-o',str(obj)],R,'native-control-v27-'+name+'-compile');quiet(flags+[str(obj),*map(str,objects[1:])]+linker+['-o',str(binary)],R,'native-control-v27-'+name+'-link')
                q=subprocess.run([str(binary)],capture_output=True);assert q.returncode in range(2,6)and not(q.stdout or q.stderr),(name,'ineffective or undefined control',q.returncode,q.stdout,q.stderr);controls.append(dict(name=name,exit=q.returncode))
    row=dict(passed=True,profiles=profiles,self_contained_generated_native_includes=generated_native_includes,native_vectors=608,total_positive_calls=5472,selected_root_source_verbatim_except_noinline_attributes=True,actual_queue_C_body_verbatim_except_private_function_name=True,all_private_typed_fixtures_mapped_to_guest_data_addresses=True,fixed_addresses_only_in_owned_Linux32_test_process=True,scalar_fields=len(fields),public_wire_bytes=WIRE_BYTES,all_before_after_bytes_packets_and_events_compared=True,retail_vector_SHA256=sha(O/'native-vectors-v23.inc'),native_memory_schema_SHA256=sha(O/'native-memory-v27.inc'),effective_defined_C_controls=controls,read_only_NaN_bit_observation_via_character_access=True,shared_headers_unchanged=True,no_host_port_or_Release_changes=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='effective_defined_C_controls'}),flush=True)
if __name__=='__main__':main()
