"""Separate-TU native32 target/provider/caller typing with an effective arity control."""
from tools.experiments import game_stage_threshold_factory_1516295c_match as p
import json,subprocess
def main():
    text=(p.O/'native-O2.c').read_text();lo=text.index(p.SIGNATURE+' {');hi=text.index('\n}',lo)+2;prefix=text[:lo];body=text[lo:hi];suffix=text[hi:]
    common=prefix.replace('f32 D_800A6880[5]','extern f32 D_800A6880[5]');assert common!=prefix
    target=p.O/'lto-target.c';target.write_bytes((common+body+'\n').encode());provider=p.O/'lto-provider.c';provider.write_bytes((prefix+suffix+'\nu8 D_80095B48[8],D_80095B4C[8],D_80095B50[8];\n').encode())
    caller=(p.O/'selected-caller-source.c').read_text();a,b=p.function_span(caller,'func_15009990');callerbody=caller[a:b];f=p.O/'lto-caller.c';f.write_bytes((common+'\nextern u8 D_80095B48[],D_80095B4C[],D_80095B50[];\n__attribute__((used)) '+callerbody+'\n').encode())
    args=json.loads((p.O/'native.json').read_bytes())['profiles']['O2']['command'];i=args.index(str(p.O/'native-O2.c'));args[i:i+1]=[str(target),str(provider),str(f)];args=['-O3' if a=='-O2' else a for a in args];args[1:1]=['-flto','-Werror=lto-type-mismatch'];exe=p.O/'native-lto.exe';args[args.index('-o')+1]=str(exe)
    q=subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/'native-lto-compile.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,q.stderr[-2500:];q=subprocess.run([str(exe)],capture_output=True);assert q.returncode==0,(q.returncode,q.stdout,q.stderr)
    wrong=p.O/'lto-wrong-target.c';signature=p.SIGNATURE[:-1]+', s32 wrong_argument)';badbody=body.replace(p.SIGNATURE,signature).replace('    struct225 *record;','    struct225 *record;\n    if (wrong_argument) return NULL;');wrong.write_bytes((common.replace(p.SIGNATURE,signature)+badbody+'\n').encode());bad=[str(wrong) if a==str(target) else str(p.O/'native-lto-wrong.exe') if a==str(exe) else a for a in args];q=subprocess.run(bad,cwd=p.R,capture_output=True,text=True);(p.O/'native-lto-wrong-compile.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode!=0 and 'lto-type-mismatch' in q.stderr,q.stderr[-2000:]
    pins=json.loads((p.O/'sdk-layout.json').read_bytes());assert pins['pins']==23 and pins['effective_wrong_header_offset_controls']==2
    report=dict(function=p.FN,separate_translation_units=3,native_LTO_cases=json.loads((p.O/'native.json').read_bytes())['cases_per_profile'],actual_typed_C_caller_compiled_and_retained=True,actual_typed_C_caller_runtime_in_this_fixture=False,typed_C_caller_IDO_all82_functions_fixed=True,prototype_parameters=13,pointer_return=True,effective_wrong_arity_LTO_control=True,reused_IDO_native_layout_pins=23,reused_layout_receipt_sha256=p.sha(p.O/'sdk-layout.json'),shared_headers_unchanged=True,source_installed=False,matching_credit=0)
    (p.O/'abi.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
