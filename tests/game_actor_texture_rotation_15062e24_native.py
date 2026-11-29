"""SDK32 source, separate caller TU, full canonical public bytes and ABI controls.

The source runs with a bounded opaque helper, not the original trig helper.
Typed native cells are encoded big endian for complete byte comparison.
"""
from pathlib import Path
from tools.experiments import game_actor_texture_rotation_15062e24_packet as target_packet
from dataclasses import replace
import hashlib,json,shutil,struct,subprocess,sys,tempfile
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_actor_texture_rotation_15062e24_reference import *
from tools.experiments.game_remaining_donor_candidates import function_span
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
REGIONS=((ACTORS,26*812),(SECTIONS,187*4),(COORDINATES,187*4),(PAGE,1),
    (ROWS[0],768),(ROWS[1],768),(COORDS[0],1024),(COORDS[1],1024),(VERTEX,16384))
assert sum(n for _,n in REGIONS)==42577
def canonical(m):return bytes(m[p+i] for p,n in REGIONS for i in range(n))
def main():
    target_packet.prepare()
    assert json.loads((O/'guest.json').read_bytes())['executions']==3696
    native=O/'native';native.mkdir(exist_ok=True)
    # Own the native reference backend separately from any running guest job.
    # Never relink a shared library that another process has already mapped.
    if fp32._library is None:
        fp32.O=native/'fp-reference';fp32.O.mkdir(exist_ok=True)
        shutil.copyfile(O/'f32_sse.c',fp32.O/'f32_sse.c')
    for suffix,name in [('runtime.c','native_runtime.c'),('runtime.h','native_runtime.h'),('harness.c','native_harness.c')]:
        src=target_packet.TOOLROOT/'tests/fixtures'/('game_actor_texture_rotation_15062e24_'+suffix)
        assert sha(src)==target_packet.MANIFEST['task_files'][src.relative_to(target_packet.TOOLROOT).as_posix()]
        shutil.copyfile(src,native/name if suffix.startswith('runtime') else O/name)
    rows=[replace(c,vertexOffset=0 if c.alias else c.vertexOffset) for c in cases()
          if c.alias in(0,1,3) and not(c.effects&4) and c.category<187]
    vectors=native/'vectors.bin'
    with vectors.open('wb') as f:
        f.write(struct.pack('<I',len(rows)))
        for c in rows:
            initial=fixture(c);q=reference(initial,c)
            fields=(c.category,c.vertexOffset,c.vertexCount,c.coordinateOffset,c.angle,c.sectionIndex,c.doubleSpan,c.pattern,c.effects,c.alias,c.phase,c.seed,c.fcsr,c.span0,c.span1,c.page)
            f.write(struct.pack('<16I',*map(U,fields)))
            f.write(canonical(initial));f.write(canonical(q['memory']));f.write(struct.pack('<I',len(q['calls'])))
            for (_,a),(snap,csr) in zip(q['calls'],q['observations']):
                slot,section,page,span,states=snap
                f.write(struct.pack('<18I',*a,slot,section,page,*span,*states,[0,3,2,1][csr&3]))
            f.write(struct.pack('<I',[0,3,2,1][q['fcsr']&3]))
    src=(O/'selected-source.c').read_text();a,z=function_span(src,'func_15062E24');body=src[a:z]
    proto='void func_15062E24(s32,s32,s32,s32,s32,s32,s32);\n'
    prefix='''#include <ultra64.h>
#include "structs.h"
typedef struct { u8 reserved[8]; u16 firstSpan,secondSpan; } TextureSection15062E24;
extern struct127 D_800CC2D0[26];
extern s32 D_800C6360[187];
extern TextureSection15062E24 *D_800C5338[];
extern u8 D_800BE9C0;
void func_15094AB8(Vtx *,s16 *,s32,f32,s32,s32);
'''
    target=native/'target.c';target.write_text(prefix+proto+body+'\n')
    caller=native/'caller.c';caller.write_text('#include <ultra64.h>\n'+proto+'void call_target(s32 a,s32 b,s32 c,s32 d,s32 e,s32 f,s32 g) { func_15062E24(a,b,c,d,e,f,g); }\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n103-native-'))
    shutil.copyfile(vectors,runroot/'vectors.bin');assert sha(vectors)==sha(runroot/'vectors.bin')
    def build(label,path,opt):
        exe=native/(label+'.exe');cmd=[*flags,opt,str(path),str(caller),str(O/'native_harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(native/(label+'-build.txt')).write_text(q.stdout+q.stderr)
        return q,exe,cmd
    def run(label,path,opt='-O2',expected=0):
        q,exe,cmd=build(label,path,opt);assert q.returncode==0,(label,q.stderr)
        copy=runroot/exe.name;shutil.copyfile(exe,copy);copy.chmod(0o700);assert sha(exe)==sha(copy)
        q=subprocess.run([str(copy),str(runroot/'vectors.bin')],capture_output=True,text=True)
        (native/(label+'-run.txt')).write_text(q.stdout+q.stderr)
        assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        print(json.dumps(dict(label=label,exit=q.returncode)),flush=True)
        return dict(label=label,exit=q.returncode,exe_sha256=sha(exe),command=cmd)
    profiles=[run(label,target,opt) for label,opt in [('O0','-O0'),('O2','-O2'),('O3','-O3')]]
    controls=[]
    for label,old,new in [
        ('scan-bound','index < 25','index < 24'),
        ('disabled-actor','actor->unk2FA != 0','actor->unk2FA == 0'),
        ('span-doubling','firstSpan *= 2','firstSpan *= 3'),
        ('section-stride','(u32)sectionIndex * 12','(u32)sectionIndex * 16'),
        ('coordinate-offset','(u32)coordinateOffset * 4','(u32)coordinateOffset * 2'),
        ('span-order','secondSpan, firstSpan','firstSpan, secondSpan'),
        ('angle-sign','(f32)angle','(-(f32)angle)'),
    ]:
        assert old in body,label;path=native/(label+'.c');path.write_text(prefix+proto+body.replace(old,new)+'\n')
        controls.append(run(label,path,expected=42))
    abi=[]
    path=native/'wrong-angle-width.c';path.write_text(prefix+'void func_15062E24(s32 a,s32 b,s32 c,s32 d,double e,s32 f,s32 g) {(void)a;(void)b;(void)c;(void)d;(void)e;(void)f;(void)g;}\n')
    q,_,_=build('wrong-angle-width',path,'-O2');assert q.returncode!=0 and 'lto-type-mismatch' in q.stderr and 'func_15062E24' in q.stderr
    abi.append(dict(control='angle-width',specific_LTO_type_rejection=True))
    path=native/'wrong-result.c';path.write_text(prefix+proto+'s32 func_15062E24(s32 a,s32 b,s32 c,s32 d,s32 e,s32 f,s32 g) {return a;}\n')
    q=subprocess.run([*flags,'-fsyntax-only',str(path)],cwd=R,capture_output=True,text=True)
    (native/'wrong-result-build.txt').write_text(q.stdout+q.stderr)
    assert q.returncode!=0 and 'conflicting types' in q.stderr and 'func_15062E24' in q.stderr
    abi.append(dict(control='result-contract',specific_frontend_rejection=True))
    q=dict(cases_per_profile=len(rows),executions=len(rows)*3,profiles=profiles,rounding_modes=4,
        public_bytes_compared_per_case=42577,typed_cell_endian_and_pointer_relocation_normalized=True,
        native_alias_classes=[0,1,3],overlapping_alias_vertex_offsets=[0],
        cross_width_actor_alias_and_incoming_home_mutations_guest_only=True,
        SDK32=True,separate_translation_units=True,strict_aliasing_LTO_trapping_UBSan=True,
        original_helper_or_parent_C_executed=False,opaque_helper_contract=True,
        R4300_hardware_or_FP_flag_validation_claimed=False,effective_controls=controls,specific_ABI_controls=abi,
        vectors_sha256=sha(vectors),source_sha256=sha(O/'selected-source.c'),owned_temp_root=str(runroot),matching_credit=0)
    (O/'native.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in q.items() if k not in('profiles','effective_controls')}),flush=True)
if __name__=='__main__':main()
