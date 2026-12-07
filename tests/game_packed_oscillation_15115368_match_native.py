"""Resume after v30 harness construction; correct the missing subprocess import."""
import hashlib,json,subprocess
import tools.tests.game_packed_oscillation_15115368_match_native_support as n

def main():
    report=n.O/'native-v33.json';assert not report.exists()
    code,count=n.harness()
    assert hashlib.sha256(code.encode()).hexdigest()==n.MANIFEST['native_base_SHA256']
    init='for(i=0;i<0xa0;i++)state[i]=(u8)(i*29+input[17]*11+90);'
    correction='for(i=0x5a;i<=0x5e;i+=2){u32 big=((u32)state[i]<<8)|state[i+1];store(state+i,big,2);}'
    assert init in code;code=code.replace(init,init+correction)
    source=n.O/'native-harness-v33.c';assert not source.exists();source.write_text(code)
    runs=[]
    def build_run(source,exe,opt):
        command=n.native_command(opt)+['-fstrict-aliasing','-flto','-Werror=lto-type-mismatch',str(source),'-o',str(exe)]
        q=subprocess.run(command,cwd=n.R,capture_output=True,text=True)
        (n.O/(exe.name+'-build.log')).write_text(q.stdout+q.stderr)
        if q.returncode:raise RuntimeError(q.stderr[-5000:])
        q=subprocess.run([str(exe)],cwd=n.R,capture_output=True)
        return q.returncode,command
    for opt in ('-O0','-O2','-O3'):
        status,command=build_run(source,n.O/('native-v33-'+opt[1:]),opt)
        assert status==0,(opt,status)
        runs.append(dict(optimization=opt,cases=count,exit=status,command=command))
        print(json.dumps(runs[-1]),flush=True)
    changes={
      'initial-gate':('if (state[0x4F] & 4)','if (state[0x4F] & 8)'),
      'lead-clamp':('*(s32 *)(state + 0x80) = lead;','*(s32 *)(state + 0x80) = end;'),
      'sine-amplitude':('-3.0f * sinf','-2.0f * sinf'),
      'flag-clear':('state[0x4F] &= ~0x61;','state[0x4F] &= ~0x60;'),
      'second-argument-snapshot':('sinf(angle * 3.0f)','sinf((f32)*(s32 *)(state + 0x80) * 3.0f)')}
    controls=[]
    for label,(old,new) in changes.items():
        assert old in code,label
        bad=n.O/('native-negative-v33-'+label+'.c');assert not bad.exists();bad.write_text(code.replace(old,new))
        status,command=build_run(bad,bad.with_suffix(''),'-O2');assert status>0,(label,status)
        controls.append(dict(label=label,exit=status))
    result=dict(passed=True,cases_per_optimization=count,executions=count*3,runs=runs,
      SDK32_strict_aliasing_UBSan_LTO=True,real_SDK_sine_C_body=True,
      provider_bitcast_only_type_safe_union_adaptation=True,target_body_unchanged=True,
      effective_semantic_negatives=controls,whole_parent_or_hardware_FCSR_claimed=False,
      previous_fixture_failure='v30 missing import; v31 untouched typed halfwords in wrong harness byte order; v32 isolated all three',
      source_sha256=hashlib.sha256(code.encode()).hexdigest(),source_installed=False,matching_credit=0)
    report.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='runs'}),flush=True)
if __name__=='__main__':main()
