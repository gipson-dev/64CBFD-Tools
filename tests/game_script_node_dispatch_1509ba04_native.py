"""SDK32 separate caller/source with typed backing, LTO and trapping UBSan."""
from pathlib import Path
from tools.experiments import game_script_node_dispatch_1509ba04_packet as target_packet
from dataclasses import replace
import hashlib,itertools,json,shutil,struct,subprocess,sys,tempfile
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_script_node_dispatch_1509ba04_reference import *
from tools.experiments.game_remaining_donor_candidates import function_span
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
REGIONS=((NODES,320),(MAPS[0],128),(MAPS[1],128),(STATE,204),(META,12),(DIRTY,1),(RESET_FLAGS,1),(TICK,4),(CONTEXT,4),(BP,4))
assert sum(n for _,n in REGIONS)==806
def canonical(m):return bytes(m[p+i] for p,n in REGIONS for i in range(n))
def main():
    target_packet.prepare()
    native=O/'native';native.mkdir(exist_ok=True)
    for suffix,name in [('runtime.c','native_runtime.c'),('runtime.h','native_runtime.h'),('harness.c','native_harness.c')]:
        src=target_packet.TOOLROOT/'tests/fixtures'/('game_script_node_dispatch_1509ba04_'+suffix)
        assert sha(src)==target_packet.MANIFEST['task_files'][src.relative_to(target_packet.TOOLROOT).as_posix()]
        shutil.copyfile(src,native/name if suffix.startswith('runtime') else O/name)
    rows=[]
    for i,(count,force,dirty,pattern,active,effect)in enumerate(itertools.product((0,1,2,4,8),(0,1,0xffffffff),(0,255),range(8),range(4),(0,1,2,3,4,16,32,64,119))):
        rows.append(Case(count=count,force=force,dirty=dirty,pattern=pattern,active=active,effects=effect,key=(0,7,8,64)[i%4],
            tick=(0,7,65535,0xffffffff)[i%4],stamp=(0,7,65535)[i%3],seed=i%5))
    # Bitmap may view the unsigned-byte state backing without violating aliasing.
    rows.extend(Case(count=4,force=f,dirty=255,alias=1,effects=e,key=7,pattern=p,active=p%4)for f,e,p in itertools.product((0,1),(0,1,4,16,32,64),range(8)))
    vectors=native/'vectors.bin'
    with vectors.open('wb')as f:
        f.write(struct.pack('<I',len(rows)))
        for c in rows:
            initial=fixture(c);q=reference(initial,c)
            fields=(c.count,c.force,c.dirty,c.pattern,c.active,c.alias,c.effects,c.tick,c.stamp,c.key,c.seed,c.phase)
            f.write(struct.pack('<12I',*map(U,fields)));f.write(canonical(initial));f.write(canonical(q['memory']));f.write(struct.pack('<I',len(q['calls'])))
            for(t,a),snap in zip(q['calls'],q['observations']):f.write(struct.pack('<17I',t,len(a),*(a+(0,)*(2-len(a))),*snap))
    src=(O/'selected-source.c').read_text();a,z=function_span(src,'func_1509BA04');body=src[a:z]
    proto='void func_1509BA04(s32);\n'
    prefix='''#include <ultra64.h>
#include "structs.h"
typedef struct ScriptNodeC8950 { u16 kind,stamp;u8 padding[0x14];struct ScriptNodeC8950 *next,*prev; } ScriptNodeC8950;
extern struct250 D_800D2F48;
extern struct102 *D_800D2E4C;
extern u8 D_800D2E69,D_800D2E70[204];
extern s32 D_800BE9F0,D_8003C8E0;
void func_1509C228(void);
void func_1509B764(ScriptNodeC8950 *);
s32 func_150ADAF0(ScriptNodeC8950 *,s32);
'''
    target=native/'target.c';target.write_text(prefix+proto+body+'\n')
    caller=native/'caller.c';caller.write_text('#include <ultra64.h>\n'+proto+'void call_target(s32 force) {func_1509BA04(force);}\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n104-native-'));shutil.copyfile(vectors,runroot/'vectors.bin');assert sha(vectors)==sha(runroot/'vectors.bin')
    def build(label,path,opt):
        exe=native/(label+'.exe');cmd=[*flags,opt,str(path),str(caller),str(O/'native_harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(native/(label+'-build.txt')).write_text(q.stdout+q.stderr);return q,exe,cmd
    def run(label,path,opt='-O2',expected=0):
        q,exe,cmd=build(label,path,opt);assert q.returncode==0,(label,q.stderr)
        copy=runroot/exe.name;shutil.copyfile(exe,copy);copy.chmod(0o700);assert sha(exe)==sha(copy)
        q=subprocess.run([str(copy),str(runroot/'vectors.bin')],capture_output=True,text=True);(native/(label+'-run.txt')).write_text(q.stdout+q.stderr)
        allowed=(expected,)if isinstance(expected,int)else expected
        assert q.returncode in allowed,(label,q.returncode,q.stdout,q.stderr);print(json.dumps(dict(label=label,exit=q.returncode)),flush=True)
        return dict(label=label,exit=q.returncode,exe_sha256=sha(exe),command=cmd)
    profiles=[run(label,target,opt)for label,opt in(('O0','-O0'),('O2','-O2'),('O3','-O3'))]
    controls=[]
    for label,old,new in [('active-gate','& bit) != 0 && force == 0','& bit) == 0 && force == 0'),
        ('dispatch-mode','func_150ADAF0(node, 3)','func_150ADAF0(node, 2)'),
        ('count-snapshot','index < count','index < D_800D2F48.length'),
        ('stamp-gate','D_800BE9F0 != node->stamp','D_800BE9F0 == node->stamp'),
        ('cached-next','node = next;','node = node->next;'),
        ('final-state','& bit) == 0','& bit) != 0'),
        ('context-clear','D_8003C8E0 = 0;','D_8003C8E0 = 1;')]:
        assert old in body,label;p=native/(label+'.c');p.write_text(prefix+proto+body.replace(old,new)+'\n')
        # These wrong traversals can reach an invalid node. Trapping UBSan is
        # itself the intended rejection, distinct from an observed byte mismatch.
        controls.append(run(label,p,expected=(42,-4)if label in('count-snapshot','cached-next')else 42))
    p=native/'wrong-width.c';p.write_text(prefix+'void func_1509BA04(double force) {(void)force;}\n')
    q,_,_=build('wrong-width',p,'-O2');assert q.returncode!=0 and 'lto-type-mismatch' in q.stderr and 'func_1509BA04' in q.stderr
    p=native/'wrong-result.c';p.write_text(prefix+proto+'s32 func_1509BA04(s32 force){return force;}\n')
    q=subprocess.run([*flags,'-fsyntax-only',str(p)],cwd=R,capture_output=True,text=True);assert q.returncode!=0 and 'conflicting types' in q.stderr
    (native/'wrong-result-build.txt').write_text(q.stdout+q.stderr)
    q=dict(cases_per_profile=len(rows),executions=len(rows)*3,profiles=profiles,public_bytes_compared_per_case=806,
        SDK32=True,separate_translation_units=True,strict_aliasing_LTO_trapping_UBSan=True,typed_cells_endian_and_pointers_canonicalized=True,
        actual_shared_list_layout=True,state_address_bound_to_204_byte_unsigned_backing=True,native_alias_classes=[0,1],
        mixed_width_state_node_and_incoming_home_aliases_guest_only=True,full_legacy_owner_ISO_C_or_hardware_claimed=False,
        original_helpers_executed=False,opaque_helper_contract=True,effective_controls=controls,
        specific_ABI_controls=['one_word_signed_argument_vs_double_LTO_rejection','void_result_frontend_rejection'],
        source_sha256=sha(O/'selected-source.c'),vectors_sha256=sha(vectors),owned_temp_root=str(runroot),matching_credit=0)
    (O/'native.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in q.items()if k not in('profiles','effective_controls')}),flush=True)
if __name__=='__main__':main()
