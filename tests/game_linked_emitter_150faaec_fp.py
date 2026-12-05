"""Task-local extension of the pinned SSE reference; fail closed on missing ops."""
from pathlib import Path
import ctypes,hashlib,json,subprocess
from tools.tests import game_actor_corner_quad_1506e2cc_fp32 as fp
from tools.experiments import game_linked_emitter_150faaec_match as p
O,R=p.O,p.R
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def prepare():
    where=O/'fp-reference-v2';where.mkdir(exist_ok=True)
    original=p.TOOLROOT/'tests/fixtures/game_actor_corner_quad_1506e2cc_f32_sse.c'
    source=where/'f32_with_division.c';text=original.read_text()
    marker='    case 2: result = _mm_mul_ss(x, y); break;'
    assert text.count(marker)==1 and 'case 3:' not in text
    source.write_text(text.replace(marker,marker+'\n    case 3: result = _mm_div_ss(x, y); break;'))
    library=where/'fp32_with_division.so';cmd=['gcc','-shared','-fPIC','-O2','-msse2','-mfpmath=sse','-frounding-math','-fno-fast-math','-ffp-contract=off',str(source),'-o',str(library)]
    q=subprocess.run(cmd,capture_output=True,text=True);(where/'compile.txt').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    lib=ctypes.CDLL(str(library));lib.f32_operation.argtypes=[ctypes.c_uint32]*4;lib.f32_operation.restype=ctypes.c_uint64
    fp._library=lib;fp.operation.cache_clear()
    witnesses=[]
    for rm in range(4):
        result,flags=fp.operation(fp.bits(1.),fp.bits(2.),3,rm);assert result==fp.bits(.5) and flags==0
        infinite,zero_flags=fp.operation(fp.bits(1.),fp.bits(0.),3,rm);assert infinite==0x7f800000 and zero_flags&4
        # These two checks fail under the earlier backend's default-zero arm.
        assert (0,0)!=(result,flags) and (0,0)!=(infinite,zero_flags)
        witnesses.append(dict(rm=rm,half=hex(result),half_flags=flags,divide_zero=hex(infinite),divide_zero_flags=zero_flags))
    receipt=dict(original_fixture_sha256=sha(original),extended_source_sha256=sha(source),extended_library_sha256=sha(library),only_added_opcode=3,division_witnesses=witnesses,old_missing_division_backend_rejected=True,shared_tools_fixture_unchanged=True,command=cmd,masked_SSE_reference_only=True,hardware_R4300_FP_or_traps_claimed=False)
    (where/'backend.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt
