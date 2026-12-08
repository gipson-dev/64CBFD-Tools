from tools.tests.game_animation_event_walker_1506ad30_match_native_support import *
import ast
def diagnose():
    c=list(corpus())[256];initial=fixture(c);expected,calls,obs,answer=reference(initial,c);transcript=bytearray();seen=[]
    from unittest.mock import patch
    original=Memory.snapshot
    def snapshot(m):
        transcript.extend(struct.pack('>I',calls[len(seen)]));transcript.extend(bytes(m[p]for p in PUBLIC));seen.append(1);return original(m)
    with patch.object(Memory,'snapshot',snapshot):reference(initial,c)
    report=struct.unpack('<8I',(O/'native-v38-O0-output.bin').read_bytes()[-32:])
    quiet=answer|0x00400000;wire=bytes(transcript)+struct.pack('>I',quiet)+bytes(expected.values)
    assert 0x7f800000<answer<0x7fc00000 and (zlib.crc32(wire),zlib.adler32(wire))==(report[4],report[5]),(hex(answer),report)
    result=dict(passed=True,failed_case=asdict(c),expected_float_result_bits=hex(answer),x87_quiet_result_bits=hex(quiet),
      complete_transcript_CRC32_Adler32_exactly_explained_by_returned_sNaN_quiet_bit=True,
      original_native_x87_return_ABI_not_bit_preserving_for_signaling_NaN=True,
      revised_native_SSE_return_and_argument_ABI_is_applied_to_both_typed_caller_and_callee=True,
      guest_O32_ABI_unchanged=True,source_installed=False,matching_credit=0)
    p=O/'native-ABI-v39.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
text=(TOOLROOT/'tests/game_animation_event_walker_1506ad30_match_native_support.py').read_text();tree=ast.parse(text)
node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='compile_run')
code=ast.get_source_segment(text,node).replace("'native-v38-'","'native-v39-'").replace("'-flto'","'-flto','-msseregparm'")
exec(compile(code,'<private-native-SSE-ABI-compile-run>','exec'),globals())
def main():
    dest=O/'native-v39.json';assert not dest.exists();prepare();diagnose();runs=[compile_run(opt)for opt in('-O0','-O2','-O3')]
    root=(O/'native-root-v38.c').read_text();controls=[]
    mutations={'numeric-payload':('D_800D1874 = event->payload.floating','D_800D1874 = (f32)event->payload.word'),
      'no-filter':('if (mode) {','if (0) {'),'no-callback':('if (command != 0) {','if (0) {'),
      'wrong-result':('return D_800D1878;','return D_800D1874;'),'wrong-actor-gate':('actor->unk5 == 4','actor->unk5 == 3')}
    for name,(a,b)in mutations.items():
        assert root.count(a)==1,(name,root.count(a));p=O/('native-negative-v39-'+name+'.c');assert not p.exists();p.write_text(root.replace(a,b))
        controls.append(compile_run('-O2','native-v39-negative-'+name,p,True))
    result=dict(passed=True,cases_per_profile=926,native_executions=2778,profiles=['O0','O2','O3'],effective_compiled_controls=len(controls),
      SDK32_typed_separate_caller_LTO_strict_aliasing_trapping_UBSan=True,all_pre_callback_public_bytes_CRC32_Adler32_and_final_direct_bytes_equal=True,
      callback_pointer_canonicalization_checked=True,mode_formal_u8_with_explicit_native_caller_conversion=True,
      native_msseregparm_preserves_sNaN_return_bits=True,guest_O32_ABI_not_changed=True,
      original_caller_header_dependency_guard_rebase_image_and_production_adoption_still_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
