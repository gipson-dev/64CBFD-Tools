"""Exercise the recovered C and actual selector-33 dispatcher in SDK32."""

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib, json, itertools, struct, subprocess, sys, resource, re
from tools.experiments.game_ground_emitter_151ce6d0_match import O, B, R
from tools.tests.test_game_projected_packet_draw import native_command


def f(v):
    return struct.unpack(">f", struct.pack(">f", v))[0]


def bits(v):
    return struct.unpack(">I", struct.pack(">f", v))[0]


def rand(k, n):
    return ((k * 37 + 59 * n) & 255) / 256


def urow(vs):
    return "{" + ",".join(hex(v) + "U" for v in vs) + "}"


def vectors():
    rows = []
    stats = {
        "one": 0,
        "none": 0,
        "multiple": 0,
        "mixed": 0,
        "hidden": 0,
        "success": 0,
        "attempt": 0,
    }
    for k, (base, rate, tick, view, gate) in enumerate(
        itertools.product(
            [-0.25, 0, 0.99999994, 1.0, 1.00000012, 2.0, 2.375, 4.5],
            [0.0, -250000.0, 1250000.0, 3500000.0],
            [0.5, 1.0],
            [-1, 0, 1, 3, 15, 16, 31],
            [0, 1, 2, 8, 0x8000, 0xFFFF],
        )
    ):
        increment = f(f(f(f(5624.0 + f(rand(k, 0) * 3973.0)) * f(1.0e-10)) * tick) * rate)
        a = f(f(base) + increment)
        shown = gate & ((1 << (view + 1)) - 1)
        count = 0
        hits = 0
        pattern = [0xFF, 0, 0x55, 0xAA, 0x3C, 0x81, 0x71][(k // 6 + k) % 7]
        if not shown and a > 1:
            stats["hidden"] += 1
        while a > 1.0:
            if shown:
                hits += pattern >> count & 1
                count += 1
            a = f(a - 1.0)
        assert count <= 8
        stats["one" if count == 1 else "multiple" if count else "none"] += 1
        stats["mixed"] += int(0 < hits < count)
        stats["success"] += hits
        stats["attempt"] += count
        rows.append(
            urow(
                [
                    bits(base),
                    bits(rate),
                    bits(tick),
                    view & 0xFFFFFFFF,
                    gate,
                    pattern,
                    bits(a),
                    count,
                    hits,
                ]
            )
        )
    assert all(stats.values())
    return rows, stats


PRE = r"""
#include <ultra64.h>
#include "structs.h"
"""
COMMON = r"""
#define OFF(t,f) __builtin_offsetof(t,f)
#define SAME(x,y) _Static_assert((x)==(y),#x)
SAME(sizeof(void *),4);
SAME(sizeof(struct260),36);
SAME(OFF(struct260,unk11),17);
SAME(sizeof(TrailBounds151432BC),24);
SAME(OFF(GroundEmitterRecord151CE6D0,emitter),40);
SAME(OFF(GroundEmitter151CE6D0,bounds),0);
SAME(OFF(GroundEmitter151CE6D0,rate),4);
SAME(OFF(GroundEmitter151CE6D0,accumulator),8);
SAME(OFF(GroundEmitter151CE6D0,gate),12);
SAME(OFF(GroundEmitter151CE6D0,ground),16);
SAME(OFF(GroundEmitterGate151CE6D0,visibleViews),2);
SAME(sizeof(GroundEffect151CE6D0),88);
SAME(OFF(GroundEffect151CE6D0,position),28);
SAME(OFF(GroundEffect151CE6D0,flags),64);
SAME(OFF(GroundEffect151CE6D0,gate),72);
typedef struct {u32 base,rate,tick,view,mask,pattern,end,count,hits;} Case;
static const Case rows[]={ROWS};
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int x){if(!x)done(42);}
static u32 word(f32 x){union {u32 u; f32 f;}v;v.f=x;return v.u;}
static f32 flt(u32 x){union {u32 u; f32 f;}v;v.u=x;return v.f;}
static GroundEmitterRecord151CE6D0 state;
static TrailBounds151432BC areas[2];
static GroundEmitterGate151CE6D0 gate[2];
static u32 k,draw,step,success,integerDraw,events,previous,dispatched,expired,removed;
static const Case *row;
static u32 scratch;
static f32 *pos;
static u32 rngs[]={0xffffffffu,0x80000000u,0,100,101,201,256,0x7fffffffu};
f32 D_800AAFF0=5624.0f,D_800AAFF4=3973.0f,D_800AAFF8=1.e-10f,D_800BE9A4;
s32 D_800A4AA0,D_80082FA0,D_800BE9E4;
void func_151CE6D0(struct260 *);
void func_15149264(struct260 *);
static void expire(struct260 *record){
    check(record==&state.header&&record->unkE<0&&events==0);
    expired++;
    if(k&8)record->unkE=3;
}
void func_1516972C(struct102 *record){
    check((void*)record==(void*)&state.header&&state.header.unkE<0&&events==0);
    removed++;
}
void (*D_8008A4E8[34])(struct260 *)={[33]=func_151CE6D0};
void (*D_8008A4C0[2])(struct260 *)={[1]=expire};
static f32 number(u32 n){return ((37*k+59*n)&255)*(1.f/256.f);}
f32 func_150ADA68(void){
    if (!draw)check(events==0);
    else {check(events<4 && draw==step*4+events+1);events++;}
    return number(draw++);
}
void func_151432BC(TrailBounds151432BC *b,f32 *x,f32 *z,f32 *hi,f32 *lo){
    check(events==4 && step<row->count && b==&areas[step&1]);
    check(z==x+2 && lo==x+1 && hi!=x && hi!=z && hi!=lo);
    pos=x;
    *x=1.5f+step;*z=-2.f-step;*hi=25.f+step;*lo=-7.f-step;
    events=5;
}
s32 func_1504530C(f32 *point,f32 top,HeightResult71820 *out){
    u32 ok=(row->pattern>>step)&1;
    check(events==5&&point==pos&&out==&state.emitter.ground);
    check(point[0]==1.5f+step&&point[1]==-7.f-step&&point[2]==-2.f-step&&top==25.f+step);
    out->height=84.75f+step;
    state.emitter.gate=&gate[1];state.emitter.bounds=&areas[(step+1)&1];
    state.header.pad0[1]=(u8)(220-step);
    state.header.pad0[12]=(u8)(143+step);
    previous=step++;
    events=ok?6:0;
    return ok?(step&1?1:-1):0;
}
s32 func_150ADA20(void){
    check(events==6 && success==integerDraw);
    scratch=rngs[(k+integerDraw++)&7];events=7;return (s32)scratch;
}
void *func_1513D2F0(void *descriptor,s32 table,u8 kind,u8 mode,u8 first,u8 setup,
                   u8 variant,s32 resource,s32 extra,s32 payload,u8 channel,s32 context){
    GroundEffect151CE6D0 *e=descriptor;u32 j=1+previous*4;
    check(events==7 && e->position==pos && table==(s32)&D_800A4AA0);
    check(kind==28&&!mode&&!first&&setup==34&&!variant&&!resource&&!extra&&!payload);
    check(channel==143+previous&&(u32)context==220-previous);
    check(e->type==106&&!e->variant&&e->settings==0x2203&&e->lifetime==100);
    check(!e->field08&&!e->field0C&&e->red==255&&e->green==255&&e->blue==255&&e->alpha==255);
    check(e->parameter14==10.f+25.f*number(j+2)&&e->parameter18==60.f+60.f*number(j+3));
    check(e->position[0]==1.5f+previous&&e->position[1]==84.75f+previous&&e->position[2]==-2.f-previous);
    check(word(e->field28)==word((number(j)*409.f-1308.f)*.001f));
    check(e->field2C==0.f&&e->field30==0.f&&word(e->field34)==word((23.f+121.f*number(j+1))*.001f));
    check(e->field38==0.f&&e->scale==1.f&&e->flags==0x1cc0061);
    check(e->intensity==scratch%101u+155&&e->field45==255&&!e->field46&&e->field47==7&&e->gate==&gate[0]);
    events=0;success++;return (success&1)?0:&state;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    for(dispatched=0;dispatched<2;dispatched++){
        for(k=0;k<sizeof(rows)/sizeof(rows[0]);k++){
            u32 dies;
            row=&rows[k];draw=step=success=integerDraw=events=expired=removed=0;
            gate[0].reserved=0x1234;gate[0].visibleViews=(s16)row->mask;gate[1].visibleViews=0;
            state.header.unk11=33;state.header.unk10=1;state.header.unkD=(u8)(k&1);
            state.header.pad0[12]=196;state.header.pad0[1]=209;state.header.unkE=(k&2)?5:0;
            state.emitter.bounds=areas;state.emitter.rate=flt(row->rate);
            state.emitter.accumulator=flt(row->base);state.emitter.gate=gate;
            D_80082FA0=(s32)row->view;D_800BE9A4=flt(row->tick);D_800BE9E4=2;
            if(dispatched)func_15149264(&state.header);else func_151CE6D0(&state.header);
            dies=dispatched&&((k&3)==1);
            check(expired==dies&&removed==(dies&&!(k&8)));
            check(word(state.emitter.accumulator)==row->end&&word(state.emitter.rate)==row->rate);
            check(draw==row->count*4+1&&step==row->count&&events==0);
            check(integerDraw==row->hits&&success==row->hits);
            check(state.header.unk11==33&&state.header.unk10==1);
        }
    }
    done(0);
}
"""


def replay(d, body, owner, dispatcher):
    d.mkdir()
    rows, stats = vectors()
    height = owner[
        owner.index("typedef struct HeightResult71820") : owner.index("} HeightResult71820;") + 20
    ]
    decl = PRE + height + '\n#include "functions.h"\n#include "variables.h"\n'
    prefix = body[: body.index("/* Consume one accumulated unit")]
    call = dispatcher[
        dispatcher.index("void func_15149264(") : dispatcher.index("void func_15149318(")
    ]
    # The existing expiry call uses the generic struct102 signature with a struct260 address.
    (d / "caller.c").write_text(
        decl + '#pragma GCC diagnostic ignored "-Wincompatible-pointer-types"\n' + call
    )
    (d / "driver.c").write_text(decl + prefix + COMMON.replace("ROWS", ",\n".join(rows)))
    controls = {
        "ok": None,
        "threshold": ("if (emitter->accumulator >", "if (emitter->accumulator >="),
        "mask": ("view <= D_80082FA0", "view < D_80082FA0"),
        "top": ("effect.position, top,", "effect.position, top + 1.0f,"),
        "sample": (
            "emitter->bounds, &effect.position[0], &effect.position[2]",
            "emitter->bounds, &effect.position[2], &effect.position[0]",
        ),
        "colour": ("effect.green = 255", "effect.green = 254"),
        "remainder": ("% 101U", "% 100U"),
        "height": ("effect.position[1] = emitter->ground.height", "effect.position[1] = top"),
        "meta": ("record->pad0[0xC], record->pad0[1]", "record->pad0[1], record->pad0[0xC]"),
        "factory": ("0x1C, 0, 0, 0x22", "0x1C, 0, 0, 0x23"),
        "dynamics": ("emitter->rate;", "emitter->rate * 0.5f;"),
    }

    def run(pair):
        name, change = pair
        f = d / (name + ".c")
        results = []
        if change:
            assert body.count(change[0]) == 1, change
        f.write_text(decl + (body.replace(*change) if change else body))
        for opt in ("-O0", "-O2", "-O3"):
            flags = (
                native_command(opt)
                + [
                    "-fstrict-aliasing",
                    "-Werror=lto-type-mismatch",
                    "-fno-builtin",
                    "-fno-math-errno",
                ]
                + (["-flto"] if opt != "-O0" else [])
            )
            exe = d / (name + opt + ".exe")
            q = subprocess.run(
                flags + [str(f), str(d / "driver.c"), str(d / "caller.c"), "-o", str(exe)],
                cwd=R,
                capture_output=True,
                text=True,
            )
            exe.with_suffix(".log").write_text(q.stdout + q.stderr)
            assert not q.returncode and not (q.stdout or q.stderr), (name, opt, q.stderr[:1200])
            q = subprocess.run([str(exe)], capture_output=True, timeout=10)
            assert q.returncode == (42 if change else 0), (name, opt, q.returncode)
            results.append([name, opt, q.returncode])
        return results

    choices = list(controls.items())
    results = run(choices[0])
    with ThreadPoolExecutor(max_workers=4) as pool:
        results.extend(row for group in pool.map(run, choices[1:]) for row in group)
    n = len(rows)
    r = dict(
        passed=True,
        vectors=n,
        direct=n * 3,
        actual_dispatcher=n * 3,
        total=n * 6,
        per_profile_per_path=stats,
        negative_controls=len(results) - 3,
        SDK32=True,
        UBSan_trap=True,
        strict_aliasing=True,
        actual_dispatcher_body=True,
        modeled_providers=5,
        source_installed=False,
        new_matching_credit=0,
    )
    print(r)
    r["profiles"] = results
    (d / "result.json").write_text(json.dumps(r, indent=2) + "\n")


def main():
    original = resource.getrlimit(resource.RLIMIT_CORE)
    body = (O / "candidate-v11.c").read_text()
    owner = (O / "selected-v11.c").read_text()
    assert hashlib.sha256(body.encode()).hexdigest() == json.loads(
        (O / "qualification-v12.json").read_bytes()
    )["body_sha"] and owner.endswith(body)
    try:
        resource.setrlimit(resource.RLIMIT_CORE, (0, original[1]))
        replay(O / "sdk-v14", body, owner, (B / "conker/src/game/done/game_1765E0.c").read_text())
    finally:
        resource.setrlimit(resource.RLIMIT_CORE, original)
