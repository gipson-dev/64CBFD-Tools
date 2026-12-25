"""SDK32 shared-layout qualification and exact semantic function body."""
from pathlib import Path
from tools.experiments import game_ring_parameter_decay_1515c534_packet as target_packet
import hashlib,json,shutil,struct,subprocess,sys,tempfile
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_ring_parameter_decay_1515c534_reference import *
from tools.experiments.game_remaining_donor_candidates import function_span
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    target_packet.prepare()
    return exercise(O, O/'selected-source.c')

def exercise(O, source_path, named=False):
    native=O/'native';native.mkdir(exist_ok=True)
    if fp32._library is None:
        fp32.O=native/'fp-reference';fp32.O.mkdir(exist_ok=True);shutil.copyfile(target_packet.TOOLROOT/'tests/fixtures'/('game_ring_parameter_decay_1515c534_f32_sse.c'),fp32.O/'f32_sse.c')
    for suffix,name in [('runtime.c','native_runtime.c'),('runtime.h','native_runtime.h'),('harness.c','native_harness.c')]:
        src=target_packet.TOOLROOT/'tests/fixtures'/('game_ring_parameter_decay_1515c534_'+suffix)
        assert sha(src)==target_packet.MANIFEST['task_files'][src.relative_to(target_packet.TOOLROOT).as_posix()]
        shutil.copyfile(src,native/name if suffix.startswith('runtime')else O/name)
    rows=list(cases());vectors=native/'vectors.bin'
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',len(rows)))
        for c in rows:
            m=fixture(c);q=reference(m,c)
            row=(c.flags,c.lifetime&65535,c.limit_before&65535,c.scale&65535,c.limit,c.decay_before&65535,c.stop,c.ticks,c.callback&255,c.result,c.effects,c.pattern,c.fcsr,c.count&255,c.head,int(c.connected))
            f.write(struct.pack('<16I',*row));f.write(canonical(m));f.write(canonical({**m,**q['public']}));f.write(struct.pack('<2I',q['result'],len(q['calls'])))
    src=source_path.read_text();a,z=function_span(src,'func_1515C534');body=src[a:z];a2,z2=function_span(src,'func_1515D030')
    types=src[src.index('typedef struct { f32 x, y, z; } RingMotionXYZ;'):src.index('extern s32 (*D_8008B080')]
    header=native/'ring_types.h';header.write_text('#include <ultra64.h>\ntypedef struct RingMotionOwner RingMotionOwner;\n'+types+'\n')
    prefix='#include "ring_types.h"\nextern s32 D_800BE9E4;\nextern s32 (*D_8008B084[])(u8 *,s8 *);\n#define RING_DECAY_OWNER(actor) ((RingMotionOwner *)(actor))\ns32 func_1515C534(u8 *);\n'
    target=native/'target.c';target.write_text(prefix+body+'\n'+src[a2:z2]+'\n');caller=native/'caller.c';caller.write_text('#include <ultra64.h>\nextern s32 func_1515C534(u8 *);\ns32 call_target(u8 *actor){s32 (*callback)(u8 *)=func_1515C534;return callback(actor);}\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    if named:flags.extend(['-include','cbfd_function_names.h'])
    temporary=tempfile.TemporaryDirectory(prefix='cbfd-n107-native-') if named else None
    runroot=Path(temporary.name if named else tempfile.mkdtemp(prefix='cbfd-n107-native-'));shutil.copyfile(vectors,runroot/'vectors.bin');assert sha(vectors)==sha(runroot/'vectors.bin')
    def run(label,p,opt='-O2',expected=0):
        exe=native/(label+'.exe');cmd=[*flags,opt,str(p),str(caller),str(O/'native_harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(native/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr)
        copy=runroot/exe.name;shutil.copyfile(exe,copy);copy.chmod(0o700);assert sha(exe)==sha(copy)
        q=subprocess.run([str(copy),str(runroot/'vectors.bin')],capture_output=True,text=True,timeout=30);(native/(label+'-run.txt')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        print(json.dumps(dict(label=label,exit=q.returncode)),flush=True);return dict(label=label,exit=q.returncode,command=cmd,SHA256=sha(exe))
    profiles=[run(label,target,opt)for label,opt in(('O0','-O0'),('O2','-O2'),('O3','-O3'))];controls=[]
    for label,old,new in [('limit-sign','limit < parameters->lifetimeLimit','(u32)limit < parameters->lifetimeLimit'),('fresh-payload','if (!rejected) {','parameters = RING_DECAY_OWNER(actor)->parameters;\n    if (!rejected) {'),('zero-result','return 0;','return 1;'),('FP-step','*= parameters->decayFactor','+= parameters->decayFactor')]:
        assert old in body;p=native/(label+'.c');p.write_text(prefix+body.replace(old,new)+'\n'+src[a2:z2]+'\n');controls.append(run(label,p,expected=42))
    q=dict(cases_per_profile=len(rows),executions=len(rows)*3,profiles=profiles,public_bytes_compared_per_case=sum(n for _,n in REGIONS),SDK32=True,separate_caller_translation_unit=True,
      strict_aliasing_LTO_trapping_UBSan=True,all_old_and_new_shared_layout_offsets_checked=True,actual_typed_ring_owner_points_parameters=True,two_pointer_inner_callback_ABI=True,
      actual_unchanged_remove_callback_and_safe_native_append=True,canonical_public_pointer_and_endian_conversion=True,rounding_modes=4,effective_controls=controls,
      vectors_SHA256=sha(vectors),source_SHA256=sha(source_path),owned_temp_root=str(runroot),matching_credit=0)
    if temporary:temporary.cleanup()
    (O/'native.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in q.items()if k not in('profiles','effective_controls')}),flush=True);return q
if __name__=='__main__':main()
