"""Native-preflight-gated sequence resource cleanup qualification and replay inputs."""
from pathlib import Path
import hashlib,json,os,shlex,shutil,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-sequence-resource-cleanup-1501e540-n209-private';B=PACKET/'baseline';FN='func_1501E540';SRC='conker/src/game/generated_49D30.c'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
MANIFEST=json.loads((TOOLROOT/'experiments/game_sequence_resource_cleanup_1501e540_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);proof=json.loads(receipt.read_bytes())
assert sha(receipt)==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and proof['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert proof['all_inputs_valid'] and proof['manifest_sha256']==sha(TOOLROOT/'experiments/game_sequence_resource_cleanup_1501e540_manifest.json')
assert proof['function']==FN and proof['checked_inputs']==len(MANIFEST['inputs'])
O=Path(os.environ['CBFD_REPLAY_OUTPUT']).resolve();assert PACKET in O.parents and O.name.startswith('replay-') and not O.exists();O.mkdir()
for name,digest in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/name;assert sha(src)==digest;dst=O/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
from tools.experiments.game_active_record_lookup_match import compile_owner
from tools.experiments.game_remaining_donor_candidates import function_span as scalar_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
def function_span(text,name):return scalar_span(text.replace('Gfx *'+name,'u8   '+name),name)
