"""Pinned generated-owner context for the point-effect descriptor gates."""
from pathlib import Path
import hashlib,json,struct
from tools.experiments import game_point_effect_descriptor_15156d24_packet as target_packet
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
FN='func_15156D24';SOURCE='src/game/generated_183640.c'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()


DECL = 'typedef struct {\n    ResourceMotionVector position;\n    s16 countBase, countRange;\n    s16 firstAngleBase, secondAngleBase, firstAngleRange, secondAngleRange;\n    f32 firstValueBase, firstValueRange, secondValueBase, secondValueRange;\n    u8 copiedBytes[9];\n    u8 retained31;\n    s16 shortBase, shortRange;\n    u16 fixed36;\n    f32 floatBase, floatRange;\n    u8 byteBase, byteRange;\n    s16 fixed42, fixed44;\n    u8 wideKind, radialKind;\n    u16 radialModel;\n    u8 retained4A[2];\n    u32 command, zero50;\n    s16 duration;\n    u8 retained56[2];\n    u32 zero58, zero5C;\n    u8 colorBytes[9];\n    u8 retained69[3];\n    f32 value6C, value70;\n    s16 fixed74, fixed76, fixed78;\n    u8 retained7A[2];\n    f32 value7C;\n    u32 flags;\n    u8 field84, field85;\n    s8 field86, field87;\n    u8 mode, field89, field8A, field8B, field8C;\n} PointEffectDescriptor15156D24;\nextern f32 D_800A6040, D_800A6044, D_800A6048, D_800A604C, D_800A6050;\nf32 func_150ADA68(void);\nvoid *memcpy(void *, const void *, size_t);\n\n'
