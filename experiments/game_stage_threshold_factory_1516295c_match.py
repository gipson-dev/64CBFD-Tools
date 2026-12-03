"""Sealed threshold-factory qualification inputs and phase proof."""
from pathlib import Path
import hashlib,json,os,shlex,shutil,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-stage-threshold-factory-1516295c-n202-private';B=PACKET/'baseline';FN='func_1516295C';SRC='conker/src/game_18D770.c'
MANIFEST=json.loads((TOOLROOT/'experiments/game_stage_threshold_factory_1516295c_manifest.json').read_bytes());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);proof=json.loads(receipt.read_bytes())
assert sha(receipt)==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and proof['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert proof['all_inputs_valid'] and proof['manifest_sha256']==sha(TOOLROOT/'experiments/game_stage_threshold_factory_1516295c_manifest.json')
assert proof['function']==FN and proof['checked_inputs']==len(MANIFEST['inputs'])
O=Path(os.environ['CBFD_REPLAY_OUTPUT']).resolve();assert PACKET in O.parents and O.name.startswith('replay-') and not O.exists();O.mkdir()
for name,digest in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/name;assert sha(src)==digest;dst=O/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
TYPE='/* The copied 0x30-byte payload includes the first four header bytes. */\ntypedef struct {\n    f32 unk0, unk4, unk8, unkC, unk10, unk14, unk18, unk1C, unk20;\n    s8 unk24, unk25, unk26, unk27, unk28;\n    u8 retained29[3];\n    Header header;\n} StageThresholdPayload1516295C;\n'
SIGNATURE='struct225 *func_1516295C(struct226 *owner, u8 selector, u8 kind, u8 flags, s16 duration, s8 callback, s8 tag0, s8 tag1, s8 tag2, s8 tag3, s32 extraSize, u8 priority, s32 category)'
