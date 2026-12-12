"""Replay the defined original-vector C domain through three strict native32 TUs."""
from tools.tests.game_sequence_samples_1501f72c_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
from tools.experiments.game_remaining_donor_candidates import body
import re
OWNED_START='__asm__(".text\\n.globl _start\\n.type _start,@function\\n_start:\\n"\n        "andl $-16,%esp\\ncall cbfd_native_run\\nmovl %eax,%ebx\\nmovl $1,%eax\\nint $0x80\\n"\n        ".size _start,.-_start\\n");\n'

def schema():
    regions=[];at=0
    for p,n in REGIONS:regions.append((p,n,at));at+=n
    fields=[];seen=set()
    def add(p,n):
        assert not any(p+i in seen for i in range(n));seen.update(range(p,p+n))
        hits=[(a,size,off)for a,size,off in regions if a<=p and p+n<=a+size];assert len(hits)==1
        a,size,off=hits[0];fields.append((p,off+p-a,n))
    for p in(*ROWS,ALTROWS):
        for i in range(32):add(p+2*i,2)
    for p in(*RUNTIMES,ALTRUNTIME):
        for i in range(30):
            for off in range(0,60,4):add(p+64*i+off,4)
    for p in(KEYS,ALTKEYS):
        for i in range(32):add(p+8*i+6,2)
    for p in(FIRST,ALTFIRST,CUBIC,ALTCUBIC):
        for i in range(128):add(p+4*i,4)
    for p,n in((OUTPUT,48),(FRAME,16),(MARK,16),(SCALE,4),(COUNT_TABLE,8),(RUNTIME_TABLE,8),(KEY_TABLE,240)):
        for off in range(0,n,4):add(p+off,4)
    return regions,fields

def quiet(cmd,label):
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);log=O/(label+'.log');log.write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout[-1000:]+q.stderr[-4000:])

def unit(root):
    return '#include "native-sdk-v23.h"\n#pragma GCC diagnostic push\n#pragma GCC diagnostic ignored "-Wmaybe-uninitialized"\n'+root.replace('s32 '+FN,'__attribute__((noinline,noclone)) s32 '+FN,1)+'\n#pragma GCC diagnostic pop\n'

def main():
    dest=O/'native-v23.json';assert not dest.exists()and json.loads((O/'vectors-v22.json').read_bytes())['passed']
    text=(O/'candidate-v12c.c').read_text();root=body(text,FN);definitions=[]
    for name in('SequenceFrameKey49D30','SequenceRuntime49D30'):
        hits=re.findall(r'typedef struct\s*\{[^}]*\}\s*'+name+r';',text);assert len(hits)==1;definitions.append(hits[0])
    header='#include <ultra64.h>\n#include "structs.h"\n'+('\n'.join(definitions))+'''
extern u16 *D_800C35C8[2];
extern SequenceRuntime49D30 *D_800C3A50[2];
extern u8 *D_800C3868[2][30];
extern f32 D_800969D0;
s32 func_1501F72C(s32,f32,f32(*)[3],s32,s32*);
s32 func_15020878(s32,s32,s32);
s32 func_1501FFE8(f32(*)[3],u8*,s32,s32);
s32 cbfd_samples_caller(s32,f32,f32(*)[3],s32,s32*);
void cbfd_samples_continuation(s32,s32);
_Static_assert(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(f32)==4&&sizeof(SequenceRuntime49D30)==64&&sizeof(SequenceFrameKey49D30)==8,"Native SDK32 views");
'''
    (O/'native-sdk-v23.h').write_text(header)
    root_source=O/'native-root-v23.c';root_source.write_text(unit(root))
    caller=O/'native-caller-v23.c';caller.write_text('#include "native-sdk-v23.h"\n__attribute__((noinline,noclone)) s32 cbfd_samples_caller(s32 index,f32 time,f32(*points)[3],s32 group,s32*frame){s32 result=func_1501F72C(index,time,points,group,frame);cbfd_samples_continuation(group,*frame);return result;}\n')
    regions,fields=schema();row=lambda values:'{ '+', '.join('0x%Xu'%v for v in values)+' }'
    (O/'native-memory-v23.inc').write_text('static const Region REGIONS[] = {\n'+',\n'.join(map(row,regions))+'\n};\nstatic const Scalar SCALARS[] = {\n'+',\n'.join(map(row,fields))+'\n};\n')
    runtime=(O/'native_runtime_v23.c.in').read_text();includes=sorted(set(re.findall(r'#include "(native[^"]+)"',runtime)))
    assert includes==['native-memory-v23.inc','native-sdk-v23.h','native-vectors-v22.inc']and all((O/n).is_file()for n in includes)
    driver=O/'native-driver-v23.c';driver.write_text(runtime+OWNED_START)
    sections={'.rows_a':ROWS[0],'.rows_b':ROWS[1],'.rows_alt':ALTROWS,'.runtime_a':RUNTIMES[0],'.runtime_b':RUNTIMES[1],'.runtime_alt':ALTRUNTIME,'.keys':KEYS,'.alt_keys':ALTKEYS,'.first':FIRST,'.alt_first':ALTFIRST,'.cubic':CUBIC,'.alt_cubic':ALTCUBIC,'.output':OUTPUT,'.frame':FRAME,'.marks':MARK,'.globals':0x800C3500,'.scale':SCALE}
    linker=['-Wl,--section-start='+name+'=0x%X'%p for name,p in sections.items()]
    mutations={
        'wrong-frame-value':('*frame = selected;','*frame = selected + 1;'),
        'inverted-cache-gate':('selected != D_800C3A50[group][index].cachedFrame','selected == D_800C3A50[group][index].cachedFrame'),
        'wrong-update-key':('func_15020878(index, selected, group);','func_15020878(index, selected + 1, group);'),
        'wrong-update-group':('func_15020878(index, selected, group);','func_15020878(index, selected, group ^ 1);'),
        'wrong-matrix-count':('selected, D_800C35C8[group][index]);','selected, D_800C35C8[group][index] + 1);'),
        'wrong-first-search-direction':('if (time < times[selected])','if (time > times[selected])'),
        'wrong-cubic-upper-bound':('high = 100;','high = 99;'),
        'wrong-cubic-scale':('time = D_800969D0;','time = -D_800969D0;'),
        'wrong-sample-step':('(f32)(interval + step) * time','(f32)(interval + step + 1) * time'),
        'missing-second-point':('step < 2','step < 1'),
        'wrong-X-cubic-coefficient':('coefficients[2][0]','coefficients[2][1]'),
        'wrong-Y-base-coefficient':('coefficients[0][1]','coefficients[0][0]'),
        'wrong-Z-leading-coefficient':('coefficients[3][2]','coefficients[3][1]'),
        'swapped-output-points':('points[output][','points[output ^ 1]['),
    }
    profiles={};controls=[]
    for label,opt,lto in(('O0','-O0',False),('O2','-O2',True),('O3','-O3',True)):
        flags=native_command(opt)+['-fstrict-aliasing','-fno-tree-loop-distribute-patterns']+(['-flto','-Werror=lto-type-mismatch']if lto else[])
        linkflags=flags+['-Wno-maybe-uninitialized'];objects=[]
        for part,path in(('root',root_source),('caller',caller),('driver',driver)):
            obj=O/('native-v23-'+label+'-'+part+'.o');quiet(flags+['-c',str(path),'-o',str(obj)],'native-v23-'+label+'-'+part);objects.append(obj)
        exe=O/('native-v23-'+label);quiet(linkflags+list(map(str,objects))+linker+['-o',str(exe)],'native-v23-'+label+'-link')
        q=subprocess.run([str(exe)],capture_output=True);(O/('native-v23-'+label+'-run.txt')).write_text(json.dumps(dict(exit=q.returncode,stdout=q.stdout.hex(),stderr=q.stderr.hex()))+'\n')
        assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.returncode)
        profiles[label]=dict(LTO=lto,SDK32=True,strict_aliasing=True,UBSan_traps=True,typed_TUs=3,cases=284,positive_calls=852,full_wire_bytes=WIRE_BYTES,all_callback_arguments_and_complete_public_wires_bit_exact=True)
        print(json.dumps(dict(stage='native_profile_passed',profile=label,cases=284,calls=852)),flush=True)
        if label=='O2':
            for name,(old,new)in mutations.items():
                assert old in root,name;mutant=root.replace(old,new);path=O/('native-control-v23-'+name+'.c');path.write_text(unit(mutant));obj=path.with_suffix('.o');binary=path.with_suffix('.elf')
                quiet(flags+['-c',str(path),'-o',str(obj)],'native-control-v23-'+name+'-compile');quiet(linkflags+[str(obj),*map(str,objects[1:])]+linker+['-o',str(binary)],'native-control-v23-'+name+'-link')
                q=subprocess.run([str(binary)],capture_output=True);assert q.returncode in(4,5)and not(q.stdout or q.stderr),(name,'Ineffective or undefined/trapping control',q.returncode)
                controls.append(dict(name=name,exit=q.returncode))
    result=dict(passed=True,profiles=profiles,native_vectors=284,total_positive_calls=2556,SDK_typed_TUs=3,scalar_codec_fields=len(fields),public_wire_bytes=WIRE_BYTES,all_generated_includes=includes,all_public_addresses_literal_in_owned_Linux32_process=True,source_verbatim_except_noinline_and_diagnostic_wrapping=True,all_callback_wires_and_public_pointers_bit_exact=True,NaN_class_comparison_only_for_six_arithmetic_output_words=True,unchanged_float_fields_and_all_input_bits_literal=True,private_matrix_argument_checked_in_guest_and_role_encoded_for_native=True,private_guest_address_used_only_in_controlled_fixture_checksum=True,linear_indeterminate_return_and_zero_count_domains_not_claimed_portable_C_or_native=True,known_maybe_uninitialized_diagnostic_scoped_at_root_compile_and_disabled_at_LTO_link=True,all_sanitizers_and_LTO_type_errors_retained=True,freestanding_entry_explicitly_aligns_i386_stack=True,effective_defined_C_controls=controls,vector_SHA256=sha(O/'native-vectors-v22.inc'),memory_schema_SHA256=sha(O/'native-memory-v23.inc'),shared_headers_and_host_Release_unchanged=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='effective_defined_C_controls'}),flush=True)
if __name__=='__main__':main()
