"""Exact private C under SDK32 in separate TUs with strict aliasing/LTO/UBSan."""
from tools.experiments import game_record_radial_effect_15013de8_packet as target_packet
from pathlib import Path
import hashlib,json,math,shutil,subprocess,tempfile
from tools.tests import game_record_radial_effect_15013de8_reference as g
from tools.experiments.game_remaining_donor_candidates import function_span
O=g.O;R=g.R;N=O/'replay-native'
WORDS=(0,4,8,0xc,0x10,0x14,0x18,0x1c,0x30,0x38,0x3c,0x40,0x44)
HALVES=(0x20,0x22,0x24,0x2a)
def host_record(m,p):
    b=bytearray(m[p+i]for i in range(64))
    for off,n in [(i,2)for i in range(0,10,2)]+[(0x18,4)]:b[off:off+n]=b[off:off+n][::-1]
    return list(b)
def exercise(source_path, declarations, installed, output, native_name=None):
    O=output
    N=O/'replay-native'
    N.mkdir(exist_ok=True);prior=target_packet.TOOLROOT/'tests/fixtures'
    for n in('native_runtime.h','native_runtime.c'):shutil.copyfile(prior/('game_record_radial_effect_15013de8_'+n),N/n)
    s=source_path.read_text();lo,hi=function_span(s,'func_15013DE8');body=s[lo:hi]
    assert declarations.strip()in s
    header='#ifndef N114_TYPES\n#define N114_TYPES\n#include <ultra64.h>\n#include "structs.h"\n'+declarations+'\ns32 func_150ADA20(void);\ns32 func_15013DE8(struct16 *);\n#endif\n'
    if native_name:
        assert native_name.isidentifier()
        header = '#include "cbfd_function_names.h"\n' + header
    callee = native_name or 'func_15013DE8'
    (N/'types.h').write_text(header);(N/'target.c').write_text('#include "types.h"\n'+body+'\n')
    (N/'caller.c').write_text('#include "types.h"\ns32 call_target(struct16 *p){return '+callee+'(p);}\n')
    # Each expected row comes from independent byte semantics; packet padding
    # has no C initialization contract and is not read by the original provider.
    rows=[]
    for c in g.cases():
        if c.alias:continue
        initial=g.fixture(c);expected,calls,packet=g.reference(c)
        if any(math.isnan(g.floating(int.from_bytes(packet[off:off+4],'big')))for off in WORDS if off!=0x30):continue
        rows.append(dict(case=c.__dict__,record_in=host_record(initial,c.record),record_out=host_record(expected,c.record),constants_in=[g.get(initial,p)for p in g.GLOBALS],constants_out=[g.get(expected,p)for p in g.GLOBALS],packet=list(packet),mode=calls[-1][1][3]))
    assert rows
    def brace(items):return'{'+','.join(brace(i)if isinstance(i,(list,tuple))else str(i)+'u'for i in items)+'}'
    text='typedef struct {u32 random,mutation,mode;u8 recordIn[64],recordOut[64];u32 constantsIn[10],constantsOut[10];u8 packet[72];} TestCase;\nstatic const TestCase cases[]={\n'
    for r in rows:
        c=r['case'];text+=brace([c['random'],c['mutation'],r['mode'],r['record_in'],r['record_out'],r['constants_in'],r['constants_out'],r['packet']])+',\n'
    text+='};\n';(N/'cases.h').write_text(text);(O/'replay-native-cases.json').write_text(json.dumps(rows,indent=2)+'\n')
    (N/'map.s').write_text(''' .text
.globl map_region32
.type map_region32,@function
map_region32:
pushl %ebp
pushl %ebx
pushl %esi
pushl %edi
movl 20(%esp),%ebx
movl 24(%esp),%ecx
movl $3,%edx
movl $0x32,%esi
movl $-1,%edi
xorl %ebp,%ebp
movl $192,%eax
int $0x80
popl %edi
popl %esi
popl %ebx
popl %ebp
ret
.size map_region32,.-map_region32
.section .note.GNU-stack,"",@progbits
''')
    flags=['gcc','-m32','-msse2','-mfpmath=sse','-fexcess-precision=standard','-ffp-contract=off','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(N),'-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    runroot_context=tempfile.TemporaryDirectory(prefix='cbfd-n114-native-');runroot=Path(runroot_context.name);results=[]
    def run(label,source,opt='-O2',expected=0):
        exe=N/(label+'.exe');args=flags+[opt,str(source),str(N/'caller.c'),str(target_packet.TOOLROOT/'tests/fixtures'/('game_record_radial_effect_15013de8_native_harness.c')),str(N/'native_runtime.c'),str(N/'map.s'),'-o',str(exe)]
        q=subprocess.run(args,cwd=R,capture_output=True,text=True);(N/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert hashlib.sha256(dst.read_bytes()).digest()==hashlib.sha256(exe.read_bytes()).digest()
        q=subprocess.run([str(dst)],capture_output=True,text=True,timeout=30);(N/(label+'-run.txt')).write_text(q.stdout+q.stderr)
        print(json.dumps(dict(label=label,exit=q.returncode,output=q.stdout.strip())),flush=True);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        return dict(label=label,command=args,exit=q.returncode)
    for opt in('O0','O2','O3'):results.append(run(opt,N/'target.c','-'+opt))
    controls=[]
    for label,old,new in [('missing-flag','source[0x16] |= 4;',';'),('signed-remainder','(u32)func_150ADA20() % 56U','func_150ADA20() % 56'),('wrong-mask','!= 0 ? 2 : 1, 0xFF, 1','!= 0 ? 2 : 1, 0xFE, 1')]:
        assert body.count(old)==1;p=N/(label+'.c');p.write_text('#include "types.h"\n'+body.replace(old,new)+'\n');controls.append(run(label,p,expected=42))
    old='    source[0x16] |= 4;';changed=body.replace(old,'    s32 cachedMode = *(s32 *)(source + 0x18);\n'+old).replace('*(s32 *)(source + 0x18) != 0','cachedMode != 0')
    p=N/'stale-mode.c';p.write_text('#include "types.h"\n'+changed+'\n');controls.append(run('stale-mode',p,expected=42))
    q=dict(cases_per_profile=len(rows),executions=3*len(rows),profiles=results,controls=controls,SDK32=True,separate_caller_and_provider_TUs=True,strict_aliasing_LTO_trapping_UBSan=True,binary32_SSE_rounding=True,all69_initialized_packet_bytes_compared_directly=True,all64_record_bytes_and_all10_globals_compared_directly=True,helper_order_and_all_arguments_checked=True,guest_only_literal_address_aliases=True,native_NaN_payload_matching_claimed=False,source_SHA256=hashlib.sha256(source_path.read_bytes()).hexdigest(),source_installed=installed,matching_credit=0)
    (O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','controls')}),flush=True)
    runroot_context.cleanup()
    return q

def main():
    target_packet.prepare()
    installed=target_packet.installed()
    source_path=R/target_packet.MANIFEST['source'] if installed else O/'qualified-source.c'
    declarations=(O/'declarations.c').read_text().replace('u8, u8, s32, u8, s32','u8, u8, u8, u8, s32')
    exercise(source_path, declarations, installed, O)

if __name__=='__main__':main()
