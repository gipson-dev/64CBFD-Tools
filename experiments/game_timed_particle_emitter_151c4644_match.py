"""Native-preflight-gated, direct119-word timed particle emitter qualification."""
from pathlib import Path
import hashlib,json,os,shutil,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-timed-particle-emitter-151c4644-n221-private';B=PACKET/'baseline';FN='func_151C4644';SRC='conker/src/game/generated_1EF500.c';FLAGS=('-O2','-g3')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
MANIFEST=json.loads((TOOLROOT/'experiments/game_timed_particle_emitter_151c4644_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);proof=json.loads(receipt.read_bytes())
assert sha(receipt)==os.environ['CBFD_INPUT_PREFLIGHT_SHA256']and proof['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert proof['all_inputs_valid']and proof['manifest_sha256']==sha(TOOLROOT/'experiments/game_timed_particle_emitter_151c4644_manifest.json')
assert proof['function']==FN and proof['checked_inputs']==len(MANIFEST['inputs'])
SOURCE_INSTALLED=proof['source_installed']
O=Path(os.environ['CBFD_REPLAY_OUTPUT']).resolve();assert PACKET in O.parents and O.name.startswith('replay-')and not O.exists();O.mkdir()
for name,digest in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/name;assert sha(src)==digest;dst=O/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
from tools.experiments.game_remaining_donor_candidates import compile_owner
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.pad_generated_object import parse_object
from tools.tests.game_owner_pool import normalized_pools
DECLS='#include "structs.h"\nextern s32 D_800BE9E4;\nextern f32 D_800AAA80, D_800AAA84;\nf32 func_150ADA68(void);\ns32 func_150ADA20(void);\nstruct260 *func_15149130(s16, s8, s8, s8, u8, u8, struct37 *, u8, s32);\nvoid *memcpy(void *, const void *, u32);\n\n'
BODY='/* Emit a complete particle packet when the timer expires, then rearm it.\n * The legacy factory carries its payload size in a pointer-sized address word. */\nvoid func_151C4644(struct260 *record) {\n    struct260 *created;\n    f32 packet[17];\n    u8 *data = (u8 *)record + 0x28;\n    u32 randomValue;\n\n    *(u32 *)(data + 4) -= (u32)D_800BE9E4;\n    if (*(s32 *)(data + 4) < 0) {\n        packet[0] = *(f32 *)(data + 0x1C);\n        packet[1] = *(f32 *)(data + 0x20);\n        packet[2] = *(f32 *)(data + 0x24) * func_150ADA68();\n        packet[3] = *(f32 *)(data + 0x24) * func_150ADA68();\n        packet[4] = func_150ADA68() * D_800AAA80;\n        packet[5] = func_150ADA68() * D_800AAA84;\n        packet[6] = *(f32 *)(data + 0x28);\n        packet[7] = *(f32 *)(data + 0x28);\n        packet[8] = 0.0f;\n        packet[9] = *(f32 *)(data + 0x14) +\n                    *(f32 *)(data + 0x18) * func_150ADA68();\n        packet[10] = 0.0f;\n        packet[11] = (*(s16 **)data)[0];\n        packet[12] = (*(s16 **)data)[1];\n        packet[13] = (*(s16 **)data)[2];\n        packet[14] = *(f32 *)(data + 0x2C);\n        packet[15] = *(f32 *)(data + 0x30);\n        packet[16] = *(f32 *)(data + 0x34);\n        randomValue = (u32)func_150ADA20();\n        created = func_15149130(\n            (s16)((u32)*(s16 *)(data + 0x10) +\n                  randomValue % (u32)(*(s16 *)(data + 0x12) + 1)),\n            -1, 0x2B, -1, 1, 0, (struct37 *)sizeof(packet),\n            ((u8 *)record)[0xC], ((u8 *)record)[1]);\n        if (created != NULL) {\n            memcpy((u8 *)created + 0x28, packet, sizeof(packet));\n        }\n        randomValue = (u32)func_150ADA20();\n        *(u32 *)(data + 4) = *(u32 *)(data + 8) +\n                            randomValue % (*(u32 *)(data + 0xC) + 1U);\n    }\n}'
def recover(body=BODY):
    text = (B / SRC).read_text()
    stub = 's32 ' + FN + '() {\n    return 0;\n}'
    assert text.count(stub) == 1
    return text.replace(stub, DECLS + body)
