from pathlib import Path
import hashlib,json,struct
from tools.experiments import game_linked_effect_constructor_151cd4c0_packet as target_packet
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
FN='func_151CD4C0';SOURCE='src/game/generated_1FA770.c'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.pad_generated_object import parse_object
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
text=(O/'selected-snapshot-source.c').read_text()
DECLARATIONS=text[text.index('extern f32 D_800AAFB4'):text.index('void func_151CE47C')]
