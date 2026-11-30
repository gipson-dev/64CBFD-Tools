from tools.experiments import game_vm_oscillator_150ae2a0_packet as target_packet
"""Exact typed C/SDK32, separate TUs, callback contract, aliases and source controls."""
from pathlib import Path
import hashlib,json,shutil,subprocess,tempfile
from tools.tests import game_vm_oscillator_150ae2a0_guest as g
from tools.experiments.game_remaining_donor_candidates import function_span
R=g.R;O=g.O;N=O/'replay-native';G=(g.TIME,*g.COEFS)

def host_bytes(memory,p):
    b=bytearray(g.data(memory,p,384));fields=set(g.FIELDS)|{a-p for a in G if p<=a<a+4<=p+384}
    for off in fields:b[off:off+4]=b[off:off+4][::-1]
    return list(b)

def main():
    target_packet.prepare()
    N.mkdir(exist_ok=True);prior=target_packet.TOOLROOT/'tests/fixtures'
    for n in('native_runtime.c','native_runtime.h','map.s'):shutil.copyfile(prior/('game_vm_oscillator_150ae2a0_'+n),N/n)
    source_path=R/target_packet.MANIFEST['source']if target_packet.installed()else O/'qualified-source.c';source=source_path.read_text();lo,hi=function_span(source,'func_150AE2A0');body=source[lo:hi];declarations=source.split('/* The script interpreter')[0]
    header='#ifndef N124_TYPES\n#define N124_TYPES\n'+declarations+'\ns32 func_150AE2A0(PlanarOscillatorActor150AE2A0 *);\ntypedef s32 (*OscillatorCallback150AE2A0)(PlanarOscillatorActor150AE2A0 *);\nextern OscillatorCallback150AE2A0 D_800898B0[25];\n#endif\n'
    (N/'types.h').write_text(header);prefix='#include "types.h"\n';(N/'target.c').write_text(prefix+body+'\n')
    (N/'caller.c').write_text(prefix+'''s32 call_target(PlanarOscillatorActor150AE2A0 *actor){return func_150AE2A0(actor);}
u8 call_registered(PlanarOscillatorActor150AE2A0 *actor,u8 flag){u8 index=((u8 *)actor)[0x71];if(index&&D_800898B0[index](actor)==0)flag=1;return flag;}
''')
    aliases=''
    for name in('D_800BE9A4','D_8009F750','D_8009F754','D_8009F758','D_8009F75C'):aliases+='.globl '+name+'\n.set '+name+',0x'+name[2:]+'\n'
    (N/'bindings.s').write_text(aliases+'.section .note.GNU-stack,"",@progbits\n');rows=[];seen=set()
    for c in g.cases():
        if c.phase or c.alias>=0:continue
        memory=g.fixture(c);memory[c.record+0x71]=11;values=[g.get(memory,p)for p in(*G,*(c.record+off for off in g.FIELDS))]+list(c.results)
        if any(v&0x7f800000==0x7f800000 for v in values):continue
        model=g.Semantics(c,memory);model.run();row=dict(record=c.record,mutation=c.mutation,flag=c.seed&255,args=[a[0]for t,a in model.calls],results=list(c.results),globalsIn=[g.get(memory,p)for p in G],globalsOut=[g.get(model.m,p)for p in G],actorIn=host_bytes(memory,c.record),actorOut=host_bytes(model.m,c.record))
        key=json.dumps(row,sort_keys=True)
        if key not in seen:seen.add(key);rows.append(row)
    def brace(v):return'{'+','.join(brace(i)if isinstance(i,(list,tuple))else str(i&0xffffffff)+'u'for i in v)+'}'
    names=list(rows[0]);text='typedef struct {u32 record,mutation,flag,args[4],results[4],globalsIn[5],globalsOut[5];u8 actorIn[384],actorOut[384];} TestCase;\nstatic const TestCase cases[]={\n'
    for row in rows:text+=brace([row[n]for n in names])+',\n'
    (N/'cases.h').write_text(text+'};\n')
    flags=['gcc','-m32','-msse2','-mfpmath=sse','-fexcess-precision=standard','-ffp-contract=off','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I','conker/include/2.0L/PR','-I',str(N),'-fstrict-aliasing','-fno-builtin','-flto','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error']
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n124-native-'))
    def run(label,path,opt='-O2',expected=0):
        exe=N/(label+'.exe');args=flags+[opt,str(path),str(N/'caller.c'),str(target_packet.TOOLROOT/'tests/fixtures'/('game_vm_oscillator_150ae2a0_native_harness.c')),str(N/'native_runtime.c'),str(N/'map.s'),str(N/'bindings.s'),'-o',str(exe)]
        q=subprocess.run(args,cwd=R,capture_output=True,text=True);(N/(label+'-build.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);q=subprocess.run([str(dst)],capture_output=True,text=True,timeout=30);(N/(label+'-run.txt')).write_text(q.stdout+q.stderr)
        print(json.dumps(dict(label=label,exit=q.returncode,output=q.stdout.strip())),flush=True);assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr);return dict(label=label,command=args,exit=q.returncode)
    profiles=[run(opt,N/'target.c','-'+opt)for opt in('O0','O2','O3')];controls=[]
    simple=[('wrong-first-rate',body.replace('D_8009F750 *','D_8009F754 *')),('bypass-first-wrap',body.replace('state->phaseX = func_15144B68(state->phaseX);','state->phaseX = state->phaseX;')),('wrong-Z-store',body.replace('actor->z =','actor->x =')),('wrong-return',body.replace('return 1;','return 0;'))]
    # Timestep caching is discriminated by the guest's overlapping-address case;
    # native objects remain disjoint, so that mutation is intentionally equivalent.
    simple.append(('missing-phase-advance',body.replace('actor->oscillator.phaseX += D_8009F750 * D_800BE9A4;', 'actor->oscillator.phaseX += 0.0f;')))
    changed=body.replace('    PlanarOscillatorState150AE2A0 *state;','    PlanarOscillatorState150AE2A0 *state;\n    f32 phaseZ;').replace('    state = &actor->oscillator;','    phaseZ = actor->oscillator.phaseZ;\n    state = &actor->oscillator;').replace('func_15144B68(state->phaseZ)','func_15144B68(phaseZ)');simple.append(('cached-second-phase',changed))
    changed=body.replace(' * D_8009F758',' * amplitude').replace('    PlanarOscillatorState150AE2A0 *state;','    PlanarOscillatorState150AE2A0 *state;\n    f32 amplitude = D_8009F758;');simple.append(('stale-X-amplitude',changed))
    for label,changed in simple:
        assert changed!=body,label;p=N/(label+'.c');p.write_text(prefix+changed+'\n');controls.append(run(label,p,expected=42))
    q=dict(cases_per_wrapper_profile=len(rows),wrappers=['direct_typed_call','typed_registration_window_contract'],executions=6*len(rows),index_zero_bypass_executions=3*len(rows),profiles=profiles,controls=controls,SDK32=True,separate_target_caller_provider_TUs=True,binary32_SSE=True,strict_aliasing_LTO_trapping_UBSan=True,all384_actor_bytes_and_live_globals_compared=True,all256_flag_and_padding_patterns=True,overlapping_aggregate_scalar_lifetimes_guest_only=True,only_finite_inputs_used_natively=True,NaN_payload_or_hardware_FCSR_claimed=False,source_SHA256=hashlib.sha256(source_path.read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','controls')}),flush=True)
if __name__=='__main__':main()
