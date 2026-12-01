"""Pinned generated-owner context for the timed-point effect gates."""
from pathlib import Path
import hashlib,json,struct
from tools.experiments import game_timed_point_effect_15156b54_packet as target_packet
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
FN='func_15156B54';SOURCE='src/game/generated_183640.c'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

DECL = 'typedef struct {\n    f32 x, y, z;\n    u32 retained0C;\n} ResourceEffectPoint15156B54;\nextern ResourceEffectPoint15156B54 D_800DCA30[3][10];\ns32 func_150ADA20(void);\n/* Unrecovered helper; the observed call passes a point and an unsigned byte. */\ns32 func_15156D24();\nstruct225 *func_151602C0(Header *, Header2 *, s32, s32, s32, s32, u8, u8, s32, u8, s32);\n\n'
