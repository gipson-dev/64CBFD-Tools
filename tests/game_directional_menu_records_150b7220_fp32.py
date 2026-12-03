"""Exact integer rounding plus independently checked masked SSE int32 conversion."""
import ctypes,json,random,subprocess
from functools import lru_cache
from tools.experiments import game_directional_menu_records_150b7220_match as p
@lru_cache(maxsize=65536)
def convert(word,rm=0):
    assert rm in range(4);signed=((word&0xffffffff)^0x80000000)-0x80000000
    if signed==0:return 0,0
    negative=signed<0;magnitude=abs(signed);exponent=magnitude.bit_length()-1
    if exponent<=23:significand=magnitude<<(23-exponent);remainder=0
    else:
        shift=exponent-23;significand=magnitude>>shift;remainder=magnitude&((1<<shift)-1)
        increment=(remainder>(1<<(shift-1)) or remainder==(1<<(shift-1)) and significand&1) if rm==0 else bool(remainder) and ((rm==2 and not negative) or (rm==3 and negative))
        significand+=int(bool(increment))
        if significand==1<<24:significand>>=1;exponent+=1
    return (int(negative)<<31)|((exponent+127)<<23)|(significand&0x7fffff),32 if remainder else 0
def main():
    source=p.R/'tools/tests/fixtures/game_actor_texture_rotation_15062e24_fp32_sse.c';text=source.read_text()
    assert text.count('case 32: result = _mm_cvtsi32_ss(_mm_setzero_ps(), (int32_t)a); break;')==1
    f=p.O/'convert-sse.c';f.write_bytes(text.encode());library=p.O/'convert-sse.so'
    args=['gcc','-shared','-fPIC','-O2','-msse2','-mfpmath=sse','-frounding-math','-fno-fast-math','-ffp-contract=off',str(f),'-o',str(library)]
    q=subprocess.run(args,capture_output=True,text=True);assert q.returncode==0,q.stderr
    lib=ctypes.CDLL(str(library));lib.f32_operation.argtypes=[ctypes.c_uint32]*4;lib.f32_operation.restype=ctypes.c_uint64
    known=[(0,0,0),(1,0,0x3f800000),(0xffffffff,0,0xbf800000),(16777217,0,0x4b800000),(16777217,2,0x4b800001),(0xfeffffff,3,0xcb800001),(0x7fffffff,0,0x4f000000),(0x7fffffff,1,0x4effffff),(0x80000000,0,0xcf000000)]
    for word,rm,want in known:assert convert(word,rm)[0]==want,(word,rm,convert(word,rm),hex(want))
    rng=random.Random(0x150b7220);values=[0,1,0xffffffff,0x80000000,0x7fffffff,16777215,16777216,16777217,0xfeffffff]+[rng.getrandbits(32) for _ in range(2048)]
    checks=0
    for word in values:
        for rm in range(4):
            actual=lib.f32_operation(word,0,32,rm);want,status=convert(word,rm)
            assert (actual&0xffffffff,actual>>32)==(want,status),(hex(word),rm,hex(actual),hex(want),status);checks+=1
    report=dict(function=p.FN,known_checks=len(known),integer_rounding_vs_independent_SSE_checks=checks,rounding_modes=4,all_int32_conversion_results_include_inexact_status=True,backend_parent_sha256=p.sha(source),backend_source_sha256=p.sha(f),backend_library_sha256=p.sha(library),command=args,masked_SSE_only=True,R4300_trap_cause_or_denormal_emulation=False,matching_credit=0)
    (p.O/'fp32-convert.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in report.items() if k!='command'}),flush=True)
if __name__=='__main__':main()
