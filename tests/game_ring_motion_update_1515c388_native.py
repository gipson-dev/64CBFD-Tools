"""Selected semantic C, real SDK32 layout, separate caller and LTO/UBSan."""
from pathlib import Path
from tools.experiments import game_ring_motion_update_1515c388_packet as target_packet
import hashlib,json,shutil,struct,subprocess,sys,tempfile
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_ring_motion_update_1515c388_reference import *
from tools.experiments.game_remaining_donor_candidates import function_span
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    target_packet.prepare()
    native=O/'native';native.mkdir(exist_ok=True)
    if fp32._library is None:
        fp32.O=native/'fp-reference';fp32.O.mkdir(exist_ok=True);shutil.copyfile(target_packet.TOOLROOT/'tests/fixtures'/('game_ring_motion_update_1515c388_f32_sse.c'),fp32.O/'f32_sse.c')
    for suffix,name in [('runtime.c','native_runtime.c'),('runtime.h','native_runtime.h'),('harness.c','native_harness.c')]:
        src=target_packet.TOOLROOT/'tests/fixtures'/('game_ring_motion_update_1515c388_'+suffix)
        assert sha(src)==target_packet.MANIFEST['task_files'][src.relative_to(target_packet.TOOLROOT).as_posix()]
        shutil.copyfile(src,native/name if suffix.startswith('runtime')else O/name)
    rows=[]
    for c in cases():
        if c.connected or(c.capacity==4 and c.callback in(-1,1)and c.pattern in(0,4,7)and c.count in(0,3)and c.effects in(0,2,7)):
            rows.append(c)
    vectors=native/'vectors.bin'
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',len(rows)))
        for c in rows:
            m=fixture(c);q=reference(m,c)
            f.write(struct.pack('<10I',c.capacity,c.tail,c.head,c.count&255,c.callback&255,c.result,c.effects,c.pattern,c.fcsr,int(c.connected)))
            f.write(canonical(m));f.write(canonical({**m,**q['public']}));f.write(struct.pack('<2I',q['result'],len(q['calls'])))
    src=(O/'selected-source.c').read_text();a,z=function_span(src,'func_1515C388');body=src[a:z];a2,z2=function_span(src,'func_1515D030')
    types=src[src.index('typedef struct { f32 x, y, z; } RingMotionXYZ;'):src.index('extern s32 (*D_8008B080')]
    header=native/'ring_types.h';header.write_text('#include <ultra64.h>\ntypedef struct RingMotionOwner RingMotionOwner;\n'+types+'\n')
    prefix='#include "ring_types.h"\nextern f32 D_800BE9A4;\nextern s32 (*D_8008B080[])(u8 *,s8 *);\n#define RING_MOTION_OWNER(actor) ((RingMotionOwner *)(actor))\ns32 func_1515C388(u8 *);\n'
    target=native/'target.c';target.write_text(prefix+body+'\n'+src[a2:z2]+'\n')
    caller=native/'caller.c';caller.write_text('#include <ultra64.h>\nextern s32 func_1515C388(u8 *);\ns32 call_target(u8 *actor){s32 (*callback)(u8 *)=func_1515C388;return callback(actor);}\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n106-native-'));shutil.copyfile(vectors,runroot/'vectors.bin');assert sha(vectors)==sha(runroot/'vectors.bin')
    def run(label,p,opt='-O2',expected=0):
        exe=native/(label+'.exe');cmd=[*flags,opt,str(p),str(caller),str(O/'native_harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(native/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,q.stderr)
        copy=runroot/exe.name;shutil.copyfile(exe,copy);copy.chmod(0o700);assert sha(exe)==sha(copy)
        q=subprocess.run([str(copy),str(runroot/'vectors.bin')],capture_output=True,text=True,timeout=30);(native/(label+'-run.txt')).write_text(q.stdout+q.stderr);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        print(json.dumps(dict(label=label,exit=q.returncode)),flush=True);return dict(label=label,exit=q.returncode,command=cmd,SHA256=sha(exe))
    profiles=[run(label,target,opt)for label,opt in(('O0','-O0'),('O2','-O2'),('O3','-O3'))]
    controls=[]
    for label,old,new in [('coefficient','* 0.5f','* 0.25f'),('cached-points','points[RING_MOTION_OWNER(actor)->tail].position;\n    } else','RING_MOTION_OWNER(actor)->points[RING_MOTION_OWNER(actor)->tail].position;\n    } else'),('zero-result','return 0;','return 1;'),('velocity','point->velocityY +=','point->velocityY -=')]:
        assert old in body;path=native/(label+'.c');path.write_text(prefix+body.replace(old,new)+'\n'+src[a2:z2]+'\n');controls.append(run(label,path,expected=42))
    q=dict(cases_per_profile=len(rows),executions=len(rows)*3,profiles=profiles,public_bytes_compared_per_case=sum(n for _,n in REGIONS),SDK32=True,
      separate_caller_translation_unit=True,strict_aliasing_LTO_trapping_UBSan=True,actual_typed_ring_owner_points_parameters=True,
      two_pointer_inner_callback_ABI=True,actual_pointer_corrected_remove_callback=True,original_append_guest_and_safe_typed_native_append=True,
      canonical_public_pointer_and_endian_conversion=True,rounding_modes=4,effective_controls=controls,vectors_SHA256=sha(vectors),source_SHA256=sha(O/'selected-source.c'),owned_temp_root=str(runroot),matching_credit=0)
    (O/'native.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in q.items()if k not in('profiles','effective_controls')}),flush=True);return q
if __name__=='__main__':main()
