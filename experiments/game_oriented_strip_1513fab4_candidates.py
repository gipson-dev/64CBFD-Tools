"""Unmatched oriented-strip C study. No normalization or installation command."""
from pathlib import Path
from tools.experiments.game_remaining_donor_candidates import compile_owner
ROOT=Path(__file__).resolve().parents[2]
BUILD='conker/build/game-oriented-strip-1513FAB4-study'
SOURCE='conker/src/game_169510.c'
FUNCTION='func_1513FAB4'
ENTRY,ROM,WORDS,FRAME=0x1513FAB4,0x16CF64,336,152
RAW_SHA256='bf0a51041506e47df6713da405d0e934d6e86cf8b3e058139a9b6ffde28370bf'
CANDIDATE = r'''
/* Build the view-facing strip between the scaled endpoints. */
Vtx *func_1513FAB4(u8 *actor, u8 alternateOrder, f32 *scale, s16 view) {
    extern f32 sqrtf(f32);
    extern f32 *func_15144B34(s32);
    extern void func_150AD8B0(f32 *, f32 *, f32 *);
    Vtx *cursor, *first;
    f32 *eye;
    struct { f32 x, y, z; } delta, end, midpoint, ray, side;
    f32 length, factor, width;
    u8 fresh;
    Vtx *vertex;

    func_151D5D60(((Vtx **)(actor + 0x100)), view, 64, &cursor, &fresh);
    first = cursor;
    if (first) {
        if (fresh) {
            memcpy(((Vtx **)(actor + 0x100))[view], actor + 0xC0, 64);
            memcpy(((Vtx **)(actor + 0x100))[view] + 4, actor + 0xC0, 64);
        }
    } else {
        return NULL;
    }

    eye = func_15144B34(view);
    width = scale[0] * *(f32 *)(actor + 0x2C);
    factor = scale[1] * *(f32 *)(actor + 0x30);
    delta.x = (*(f32 *)(actor + 64)) - (*(f32 *)(actor + 52));
    delta.y = (*(f32 *)(actor + 68)) - (*(f32 *)(actor + 56));
    delta.z = (*(f32 *)(actor + 72)) - (*(f32 *)(actor + 60));
    delta.y *= factor;
    delta.z *= factor;
    delta.x *= factor;
    end.x = (*(f32 *)(actor + 52)) + delta.x;
    end.y = (*(f32 *)(actor + 56)) + delta.y;
    end.z = (*(f32 *)(actor + 60)) + delta.z;
    midpoint.x = (*(f32 *)(actor + 52)) + delta.x * 0.5f;
    midpoint.y = (*(f32 *)(actor + 56)) + delta.y * 0.5f;
    midpoint.z = (*(f32 *)(actor + 60)) + delta.z * 0.5f;
    ray.x = midpoint.x - eye[0];
    ray.y = midpoint.y - eye[1];
    ray.z = midpoint.z - eye[2];
    func_150AD8B0(&delta.x, &ray.x, &side.x);
    length = side.x * side.x + side.y * side.y + side.z * side.z;
    if (length != 0.0f) {
        factor = width / sqrtf(length);
        side.z *= factor;
        side.x *= factor;
        side.y *= factor;
    } else {
        side.x = 0;
        side.y = 0;
        side.z = 0;
    }
    /* Reuse the midpoint storage for side components shared across vertices. */
    if (alternateOrder) {
        cursor->v.ob[0] = (s32)((*(f32 *)(actor + 52)) + side.x);
        cursor->v.ob[1] = (s32)((*(f32 *)(actor + 56)) + side.y);
        cursor->v.ob[2] = (s32)((*(f32 *)(actor + 60)) + side.z);
        cursor->v.flag = 0;
        vertex = cursor + 1;
        midpoint.x = side.x;
        midpoint.y = side.y;
        midpoint.z = side.z;
        vertex->v.ob[0] = (s32)((*(f32 *)(actor + 52)) - midpoint.x);
        vertex->v.ob[1] = (s32)((*(f32 *)(actor + 56)) - midpoint.y);
        vertex->v.ob[2] = (s32)((*(f32 *)(actor + 60)) - midpoint.z);
        vertex->v.flag = 0;
        vertex = cursor + 2;
        vertex->v.flag = 0;
        vertex->v.ob[0] = (s32)(end.x - midpoint.x);
        vertex->v.ob[1] = (s32)(end.y - midpoint.y);
        vertex->v.ob[2] = (s32)(end.z - midpoint.z);
        vertex = cursor + 3;
        cursor = vertex;
        cursor->v.flag = 0;
        vertex->v.ob[0] = (s32)(end.x + midpoint.x);
        vertex->v.ob[1] = (s32)(end.y + midpoint.y);
        vertex->v.ob[2] = (s32)(end.z + midpoint.z);
    } else {
        cursor->v.ob[0] = (s32)((*(f32 *)(actor + 52)) - side.x);
        cursor->v.ob[1] = (s32)((*(f32 *)(actor + 56)) - side.y);
        cursor->v.ob[2] = (s32)((*(f32 *)(actor + 60)) - side.z);
        cursor->v.flag = 0;
        cursor++;
        midpoint.x = side.x;
        midpoint.y = side.y;
        cursor->v.ob[0] = (s32)(end.x - midpoint.x);
        cursor->v.ob[1] = (s32)(end.y - midpoint.y);
        cursor->v.ob[2] = (s32)(end.z - side.z);
        cursor->v.flag = 0;
        cursor++;
        cursor->v.ob[0] = (s32)(end.x + midpoint.x);
        cursor->v.ob[1] = (s32)(end.y + midpoint.y);
        cursor->v.ob[2] = (s32)(end.z + side.z);
        cursor->v.flag = 0;
        cursor++;
        cursor->v.ob[0] = (s32)((*(f32 *)(actor + 52)) + midpoint.x);
        cursor->v.ob[1] = (s32)((*(f32 *)(actor + 56)) + midpoint.y);
        cursor->v.ob[2] = (s32)((*(f32 *)(actor + 60)) + side.z);
        cursor->v.flag = 0;
    }
    return first;
}
'''.strip()
STUB='/* Non-matching C placeholders for asm/nonmatchings/game_169510/func_1513FAB4.s. */\ns32 func_1513FAB4(s32 arg0, s32 arg1, s32 arg2, s32 arg3) {\n    return 0;\n}'
OLD_PROTO='s32 func_1513FAB4(s32 arg0, s32 arg1, s32 arg2, s32 arg3);'
NEW_PROTO='Vtx *func_1513FAB4(u8 *actor, u8 alternateOrder, f32 *scale, s16 view);'
WRAPPERS=[('void func_1513FA2C(struct210 *arg0, s16 arg1) {\n    f32 tmp[2];\n\n    tmp[0] = 1.0f;\n    tmp[1] = 1.0f;\n    func_1513FAB4(arg0, 0, tmp, arg1);\n}', 'Vtx *func_1513FA2C(struct210 *actor, s16 view) {\n    f32 scale[2];\n\n    scale[0] = 1.0f;\n    scale[1] = 1.0f;\n    return func_1513FAB4((u8 *)actor, 0, scale, view);\n}'), ('void func_1513FA70(struct210 *arg0, s16 arg1) {\n    f32 tmp[2];\n\n    tmp[0] = 1.0f;\n    tmp[1] = 1.0f;\n    func_1513FAB4(arg0, 1, tmp, arg1);\n}', 'Vtx *func_1513FA70(struct210 *actor, s16 view) {\n    f32 scale[2];\n\n    scale[0] = 1.0f;\n    scale[1] = 1.0f;\n    return func_1513FAB4((u8 *)actor, 1, scale, view);\n}')]

def source_states(live):
    installed=CANDIDATE in live
    before,after=(live,live) if not installed else (live.replace(CANDIDATE,STUB,1).replace(NEW_PROTO,OLD_PROTO,1),live)
    if installed:
        for old,new in WRAPPERS:
            if before.count(new)!=1:raise ValueError('Study wrapper changed')
            before=before.replace(new,old,1)
    if before.count(STUB)!=1 or before.count(OLD_PROTO)!=1:raise ValueError('Study source changed')
    after=before.replace(STUB,CANDIDATE,1).replace(OLD_PROTO,NEW_PROTO,1)
    for old,new in WRAPPERS:
        if after.count(old)!=1:raise ValueError('Study predecessor wrapper changed')
        after=after.replace(old,new,1)
    if installed and after!=live:raise ValueError('Study round trip changed')
    return before,after,installed
