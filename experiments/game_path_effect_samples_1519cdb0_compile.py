"""Pinned generated-owner context for the path-effect sample gates."""
from pathlib import Path
import hashlib,json,struct
from tools.experiments import game_path_effect_samples_1519cdb0_packet as target_packet
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
FN='func_1519CDB0';SOURCE='src/game/generated_1C2C60.c'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
