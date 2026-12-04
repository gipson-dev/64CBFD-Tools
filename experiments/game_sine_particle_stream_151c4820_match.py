"""Native-preflight-gated, guarded164-word sine particle stream qualification."""
from pathlib import Path
import hashlib,json,os,shutil,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-sine-particle-stream-151c4820-n222-private';B=PACKET/'baseline';FN='func_151C4820';SRC='conker/src/game/generated_1EF500.c';FLAGS=('-O2','-g3')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
MANIFEST=json.loads((TOOLROOT/'experiments/game_sine_particle_stream_151c4820_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);proof=json.loads(receipt.read_bytes())
assert sha(receipt)==os.environ['CBFD_INPUT_PREFLIGHT_SHA256']and proof['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert proof['all_inputs_valid']and proof['manifest_sha256']==sha(TOOLROOT/'experiments/game_sine_particle_stream_151c4820_manifest.json')
assert proof['function']==FN and proof['checked_inputs']==len(MANIFEST['inputs'])
SOURCE_INSTALLED=proof['source_installed']
O=Path(os.environ['CBFD_REPLAY_OUTPUT']).resolve();assert PACKET in O.parents and O.name.startswith('replay-')and not O.exists();O.mkdir()
for name,digest in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/name;assert sha(src)==digest;dst=O/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
from tools.experiments.game_remaining_donor_candidates import compile_owner
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.pad_generated_object import parse_object
from tools.tests.game_owner_pool import normalized_pools
DECLS='extern f32 D_800BE9A4;\nf32 sinf(f32);\nvoid func_151436B4(f32, f32, f32, vertex *);\nf32 func_15144B68(f32);\nvoid *func_151C229C(void *, vertex *, void *, vertex *, u8, void *,\n    f32, f32, f32, f32, f32, u8, s32, u8, u8, u8, u8, u8, u8,\n    s8, s32, f32, u8, s8, s32, u8, s32);\n\n'
BODY='/* Accumulate emissions and advance the two sine phases for each particle. */\nvoid func_151C4820(struct260 *record) {\n    f32 *data = (f32 *)((u8 *)record + 0x28);\n    f32 reciprocal;\n    f32 age;\n    f32 ageStep;\n    f32 phase0;\n    f32 phase1;\n    f32 delta0;\n    f32 delta1;\n    f32 phaseStep0;\n    f32 phaseStep1;\n    vertex point;\n    f32 sine0;\n    f32 sine1;\n    f32 angle0;\n    f32 angle1;\n    f32 random0;\n    f32 random1;\n    u32 randomValue;\n\n    data[10] += data[9] * D_800BE9A4;\n    if (data[10] > 1.0f) {\n        reciprocal = 1.0f / data[10];\n        age = data[8] + D_800BE9A4;\n        ageStep = age * reciprocal;\n        delta0 = data[6] * D_800BE9A4;\n        delta1 = data[7] * D_800BE9A4;\n        phase0 = data[4];\n        phase1 = data[5];\n        phaseStep0 = delta0 * reciprocal;\n        phaseStep1 = delta1 * reciprocal;\n        do {\n            sine0 = sinf(phase0);\n            sine1 = sinf(phase1);\n            angle0 = sine0 * data[2] + data[0];\n            angle1 = sine1 * data[3] + data[1];\n            func_151436B4(angle0, angle1, 5.0f, &point);\n            random0 = func_150ADA68();\n            random1 = func_150ADA68();\n            randomValue = (u32)func_150ADA20();\n            func_151C229C(data + 11, &point, NULL, NULL, 0, NULL,\n                data[14], data[15], random0 * 40.0f + 55.0f,\n                random1 * 300.0f + 250.0f, data[16],\n                randomValue % 56U + 200U, 0, 0, 0, 0, 0, 0, 0,\n                -1, 0, age, 255, -1, 0,\n                ((u8 *)record)[0xC], ((u8 *)record)[1]);\n            phase0 += phaseStep0;\n            phase1 += phaseStep1;\n            age -= ageStep;\n            data[10] -= 1.0f;\n        } while (data[10] > 1.0f);\n        data[4] = func_15144B68(phase0);\n        data[5] = func_15144B68(phase1);\n        data[8] = age;\n    }\n}'
def recover(body=BODY):
    text = (B / SRC).read_text()
    stub = 's32 ' + FN + '() {\n    return 0;\n}'
    assert text.count(stub) == 1
    return text.replace(stub, DECLS + body)
