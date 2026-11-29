"""Finite SDK32 source execution in three profiles and all four rounding modes.

Independent concrete guest reference supplies complete public words and helper
observations. R4300 NaN/denormal/trap behavior and original parent C not claimed.
"""
from pathlib import Path
from tools.experiments import game_angle_pair_15038468_packet as target_packet
import hashlib,json,math,shutil,struct,subprocess,sys,tempfile
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_angle_pair_15038468_reference import cases, fixture, reference, OUT, COEFFICIENT, read, floating
from tools.experiments.game_remaining_donor_candidates import function_span
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    target_packet.prepare()
    assert json.loads((O/'guest.json').read_bytes())['executions']==3636
    assert json.loads((O/'faults.json').read_bytes())['access_fault_groups']==609
    native=O/'native';native.mkdir(exist_ok=True)
    for suffix,name in [('runtime.c','native_runtime.c'),('runtime.h','native_runtime.h'),('harness.c','native_harness.c')]:
        src=target_packet.TOOLROOT/'tests/fixtures'/('game_angle_pair_15038468_'+suffix);assert sha(src)==target_packet.MANIFEST['task_files'][src.relative_to(target_packet.TOOLROOT).as_posix()]
        shutil.copyfile(src,native/name if suffix.startswith('runtime')else O/name)
    rows=[c for c in cases()if c.alias<6 and not(c.effects&4)and all(math.isfinite(floating(x))for x in(c.x,c.y,c.z,c.first,c.second,c.coefficient,*c.returns))]
    assert {c.fcsr&3 for c in rows}==set(range(4))
    vectors=native/'vectors.bin'
    def words(m):return[read(m,OUT+4*i)for i in range(16)]+[read(m,COEFFICIENT)]
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',len(rows)))
        for c in rows:
            q=reference(fixture(c),c)
            f.write(struct.pack('<13I',c.mode,c.x,c.y,c.z,c.first,c.second,c.coefficient,*c.returns,c.alias,c.effects,c.seed,c.fcsr))
            f.write(struct.pack('<17I',*words(q['memory'])));f.write(struct.pack('<I',len(q['calls'])))
            for (_,args),(snapshot,fcsr)in zip(q['calls'],q['observations']):
                visible=struct.unpack('>17I',bytes(snapshot))
                f.write(struct.pack('<20I',*args,*visible,[0,3,2,1][fcsr&3]))
            f.write(struct.pack('<I',[0,3,2,1][q['fcsr']&3]))
    src=(O/'selected-source.c').read_text();a,z=function_span(src,'func_15038468');body=src[a:z]
    proto='void func_15038468(f32 *, f32 *, f32, f32, f32, s32);\n'
    prefix='#include <ultra64.h>\nextern f32 D_80098648;\nf32 sqrtf(f32);\nf32 func_150484A0(f32,f32);\n'
    target=native/'target.c';target.write_text(prefix+proto+body+'\n')
    caller=native/'caller.c';caller.write_text('#include <ultra64.h>\n'+proto+'void call_target(f32 *a,f32 *b,f32 x,f32 y,f32 z,s32 mode) { func_15038468(a,b,x,y,z,mode); }\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-ffp-contract=off','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    # Keep this run's IO in its own Linux temporary directory; verify both
    # copied inputs/executables byte-for-byte before executing them.
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n102-native-'));shutil.copyfile(vectors,runroot/'vectors.bin');assert sha(vectors)==sha(runroot/'vectors.bin')
    def build(label,path,opt):
        exe=native/(label+'.exe');args=[*flags,opt,str(path),str(caller),str(O/'native_harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(args,cwd=R,capture_output=True,text=True);(native/(label+'-build.txt')).write_text(q.stdout+q.stderr);return q,exe,args
    def run(label,path,opt='-O2',expected=0):
        q,exe,cmd=build(label,path,opt);assert q.returncode==0,(label,q.stderr)
        copy=runroot/exe.name;shutil.copyfile(exe,copy);copy.chmod(0o700);assert sha(exe)==sha(copy)
        q=subprocess.run([str(copy),str(runroot/'vectors.bin')],capture_output=True,text=True);(native/(label+'-run.txt')).write_text(q.stdout+q.stderr)
        assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        rec=dict(label=label,exit=q.returncode,exe_sha256=sha(exe),command=cmd);print(json.dumps(dict(label=label,exit=q.returncode)),flush=True);return rec
    profiles=[run(label,target,opt)for label,opt in [('O0','-O0'),('O2','-O2'),('O3','-O3')]]
    controls=[]
    for label,old,new in[
        ('mode0-pair','func_150484A0(x, z)','func_150484A0(z, x)'),
        ('mode1-sign','func_150484A0(-z, x)','func_150484A0(z, x)'),
        ('mode2-sign','func_150484A0(z, -x)','func_150484A0(z, x)'),
        ('mode3-plane','sqrtf(y * y + z * z)','sqrtf(x * x + z * z)'),
        ('scale-source','radiansToDegrees = D_80098648','radiansToDegrees = 1.0f'),
        ('wrap-threshold','*firstAngle > 180.0f','*firstAngle >= 180.0f'),
        ('wrap-once','*firstAngle -= 360.0f','*firstAngle -= 720.0f'),
        ('stale-second-output','*firstAngle *= radiansToDegrees;\n    *secondAngle *= radiansToDegrees;','{ f32 initialSecond = *secondAngle; *firstAngle *= radiansToDegrees; *secondAngle = initialSecond * radiansToDegrees; }'),
    ]:
        assert old in body,label;path=native/(label+'.c');path.write_text(prefix+proto+body.replace(old,new)+'\n');controls.append(run(label,path,expected=42))
    # A coefficient reload narrows the writable output/global alias semantics.
    path=native/'coefficient-reload.c';path.write_text(prefix+proto+body.replace('*secondAngle *= radiansToDegrees;','*secondAngle *= D_80098648;')+'\n');controls.append(run('coefficient-reload',path,expected=42))
    abi=[]
    path=native/'wrong-component-width.c';path.write_text(prefix+'void func_15038468(f32 *a,f32 *b,double x,f32 y,f32 z,s32 m) {(void)a;(void)b;(void)x;(void)y;(void)z;(void)m;}\n')
    q,_,_=build('wrong-component-width',path,'-O2');assert q.returncode!=0 and 'lto-type-mismatch'in q.stderr and'func_15038468'in q.stderr;abi.append(dict(control='component-width',specific_LTO_type_rejection=True))
    path=native/'wrong-result.c';path.write_text(prefix+proto+'f32 func_15038468(f32 *a,f32 *b,f32 x,f32 y,f32 z,s32 m) {return x;}\n')
    q=subprocess.run([*flags,'-fsyntax-only',str(path)],cwd=R,capture_output=True,text=True);(native/'wrong-result-build.txt').write_text(q.stdout+q.stderr);assert q.returncode!=0 and'conflicting types'in q.stderr and'func_15038468'in q.stderr;abi.append(dict(control='result-contract',local_prototype_frontend_rejection=True))
    q=dict(cases_per_profile=len(rows),executions=len(rows)*3,profiles=profiles,rounding_modes=4,public_float_words_compared=17,callback_operands_public_snapshots_and_rounding_compared=True,native_alias_classes=6,SDK32=True,strict_aliasing_trapping_UBSan_LTO=True,separate_translation_units=True,finite_input_domain=True,helper_common_opaque_semantics=True,actual_original_parent_C_executed=False,guest_only_parameter_home_aliases_excluded=True,FP_flags_and_R4300_traps_claimed=False,effective_controls=controls,specific_ABI_controls=abi,vectors_sha256=sha(vectors),source_sha256=sha(O/'selected-source.c'),owned_temp_root=str(runroot),source_installed=target_packet.installed(),matching_credit=0)
    (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','effective_controls')}),flush=True)
if __name__=='__main__':main()
