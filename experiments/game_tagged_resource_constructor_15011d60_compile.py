from pathlib import Path
import hashlib,json,struct
from tools.experiments import game_tagged_resource_constructor_15011d60_packet as target_packet
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
FN='func_15011D60';SOURCE='src/game_3F1F0.c'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
text=(O/'selected-source.c').read_text()
DECLARATIONS=text[text.index('extern u8 D_800A1C00'):text.index('void func_15011D40')]
