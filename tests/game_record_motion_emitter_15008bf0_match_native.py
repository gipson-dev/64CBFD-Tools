"""Run actual root/parent C in three typed TUs, with cached profile drivers and effective mutants."""
from tools.experiments.game_record_motion_emitter_15008bf0_match import *
from tools.tests.test_game_projected_packet_draw import native_command
import time
source=(O/'candidate-v26.c').read_text();a=source.index('s32 func_15008BF0(struct16 *record) {');BODY=source[a:];HEADER=source[:a]
HEADER+='\ntypedef s32 (*RecordEffectCallback40490)(struct16*);\nextern RecordEffectCallback40490 D_80082ECC[23];\ns32 func_15008BF0(struct16*) __attribute__((noinline,noclone));\ns32 func_1501396C(struct16*) __attribute__((noinline,noclone));\nvoid func_15143874(s16,f32,f32*,f32*) __attribute__((noinline,noclone));\nvoid func_15189900(MotionEffectDescriptor15189900*,u8) __attribute__((noinline,noclone));\n'
PARENT_BODY=(O/'parent-source-v9.c').read_text()

def command(opt):
    return native_command(opt)+['-fstrict-aliasing','-fsanitize=float-cast-overflow','-Werror=lto-type-mismatch']+(['-flto'] if opt!='-O0' else [])

def compile_unit(text,label,opt):
    source=O/('native-v37-'+label+'.c');obj=source.with_suffix('.o');assert not source.exists() and not obj.exists();source.write_text(text)
    cmd=command(opt)+['-c',source.relative_to(R).as_posix(),'-o',obj.relative_to(R).as_posix()]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);log=source.with_suffix('.compile.log');log.write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout[-1500:]+q.stderr[-3000:]);return obj

def link_run(objects,label,opt,positive,expected):
    exe=O/('native-v37-'+label+'.elf');assert not exe.exists()
    q=subprocess.run(command(opt)+[p.relative_to(R).as_posix() for p in objects]+['-o',exe.relative_to(R).as_posix()],cwd=R,capture_output=True,text=True)
    log=exe.with_suffix('.link.log');log.write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout[-1500:]+q.stderr[-3000:])
    q=subprocess.run([str(exe)],capture_output=True,timeout=60)
    if positive:assert q.returncode==0 and not q.stderr and q.stdout==struct.pack('<I',expected),(label,q.returncode,q.stdout,q.stderr)
    else:assert q.returncode in range(2,12) and not(q.stdout or q.stderr),(label,q.returncode,q.stdout,q.stderr)
    row=dict(label=label,exit=q.returncode,executable_SHA256=sha(exe),positive=positive);print(json.dumps(row),flush=True);return row

def main():
    dest=O/'native-v37.json';assert not dest.exists();vectors=json.loads((O/'vectors-v35.json').read_bytes());assert vectors['passed'] and sha(O/'native-v35-vectors.inc')==vectors['vector_SHA256']
    assert json.loads((O/'owner-sdk-v30.json').read_bytes())['passed'];driver=(O/'native_runtime_v37.c.in').read_text();runs=[];built={};start=time.monotonic();expected=2*vectors['unique_cases']
    for opt in ('-O0','-O2','-O3'):
        label=opt[1:];target=compile_unit(HEADER+BODY,label+'-target',opt);parent=compile_unit(HEADER+PARENT_BODY,label+'-parent',opt);host=compile_unit(HEADER+driver,label+'-driver',opt)
        built[opt]=(target,parent,host);runs.append(link_run((target,parent,host),label,opt,True,expected))
    variants={}
    def change(name,before,after):
        assert before in BODY,name;body=BODY.replace(before,after,1);assert body!=BODY;variants[name]=body
    for row in [('missing-flag','->flags |= 4','->flags |= 0'),('wrong-rotation','->rotationY * scale','->rotationX * scale'),('unsigned-radius','amount = ((EffectEmitter15008BF0 *)record)->radius','amount = (u16)((EffectEmitter15008BF0 *)record)->radius'),('wrong-X','->x - submission.offsetX','->y - submission.offsetX'),('wrong-Z','->z - submission.offsetZ','->x - submission.offsetZ'),('wrong-angle-offset','submission.descriptor.field00 - 64','submission.descriptor.field00 - 63'),('wrong-pitch-offset',' * scale - 64.0f',' * scale - 63.0f'),('wrong-descriptor-field02','field02 = 20','field02 = 21'),('wrong-descriptor-count','field48 = 4','field48 = 3'),('aliased-offset-outputs','&submission.offsetX, &submission.offsetZ','&submission.offsetX, &submission.offsetX'),('missing-velocity-double','submission.offsetX + submission.offsetX','submission.offsetX'),('integer-coefficient','field20 = D_80095B4C','field20 = (f32)(s32)D_80095B4C'),('wrong-root-return','return 1;','return 0;')]:change(*row)
    enabled='((EffectEmitter15008BF0 *)record)->enabled';early=BODY.replace(enabled,'enabledBefore').replace('    EmitterSubmission15008BF0 submission;','    EmitterSubmission15008BF0 submission;\n    u8 enabledBefore='+enabled+';');assert early!=BODY;variants['early-enabled']=early
    target,parent,host=built['-O2']
    for label,body in variants.items():
        mutant=compile_unit(HEADER+body,'bad-'+label+'-target','-O2');runs.append(link_run((mutant,parent,host),'bad-'+label,'-O2',False,expected))
    parent_variants={'wrong-parent-selector':PARENT_BODY.replace('arg0->unk17','arg0->unk16'),'wrong-parent-null-gate':PARENT_BODY.replace('if (func != NULL)','if (func == NULL)'),'wrong-parent-return':PARENT_BODY.replace('return 1;','return 0;')}
    for label,body in parent_variants.items():
        assert body!=PARENT_BODY;mutant=compile_unit(HEADER+body,'bad-'+label+'-parent','-O2');runs.append(link_run((target,mutant,host),'bad-'+label,'-O2',False,expected))
    row=dict(passed=True,unique_cases_per_profile=vectors['unique_cases'],native_calls_per_profile=expected,total_positive_executions=3*expected,actual_root_and_parent_body_verbatim_except_native_call_attributes=True,separate_typed_translation_units=3,profiles=['O0','O2-LTO','O3-LTO'],strict_aliasing_UBSan_and_float_cast_overflow_traps=True,FP_contract_disabled_and_single_precision=True,complete276_byte_before_after_and_both_call_wires=True,only_scalar_endianness_normalized_no_masks=True,offsets_contiguous_and_descriptor_follows_by8bytes=True,direct_and_volatile_function_pointer_calls=True,actual_struct16_callback_signature_preserved=True,Root_negative_controls=len(variants),parent_negative_controls=len(parent_variants),all_negative_controls_fail_at_runtime=True,source_SHA256=sha(O/'candidate-v26.c'),vector_SHA256=vectors['vector_SHA256'],runtime_template_SHA256=sha(O/'native_runtime_v37.c.in'),elapsed_seconds=time.monotonic()-start,runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items() if k!='runs'}),flush=True)
if __name__=='__main__':main()
