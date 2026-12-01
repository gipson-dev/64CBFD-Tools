from pathlib import Path
import hashlib,json,struct
from tools.experiments import game_segment_child_constructor_151c8fcc_packet as target_packet
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
FN='func_151C8FCC';SOURCE='src/game/generated_1F4650.c'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.pad_generated_object import parse_object
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
text=(O/'selected-snapshot-source.c').read_text()
DECLARATIONS=text[text.index('extern f32 D_800AAC70'):text.index('/* Non-matching placeholders')]
