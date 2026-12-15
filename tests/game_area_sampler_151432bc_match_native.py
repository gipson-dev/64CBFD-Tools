"""Freestanding SDK32 source replay at three optimization levels."""

from tools.tests.game_area_sampler_151432bc_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
from concurrent.futures import ThreadPoolExecutor
import resource

H = "#include <ultra64.h>\n"
COMMON = r"""
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int ok){if(!ok)done(42);}
static f32 flt(u32 u){union {f32 f;u32 v;}v;v.v=u;return v.f;}
static u32 word(f32 f){union {f32 f;u32 v;}v;v.f=f;return v.v;}
typedef struct {u8 t[44];void *source;} Emitter;
typedef struct {s16 fields[6];u32 a,flags;u64 start,finish;u32 o[4],idx[4];} Row;
#define OFF(t,f) __builtin_offsetof(t,f)
_Static_assert(OFF(TrailBounds151432BC,x)==0 && OFF(TrailBounds151432BC,y)==2 && OFF(TrailBounds151432BC,z)==4,"xyz");
_Static_assert(OFF(TrailBounds151432BC,radiusX)==6 && OFF(TrailBounds151432BC,height)==8 && OFF(TrailBounds151432BC,radiusZ)==10,"extents");
_Static_assert(OFF(TrailBounds151432BC,angle)==16 && OFF(TrailBounds151432BC,flags)==21 && sizeof(TrailBounds151432BC)==24,"bounds ABI");
_Static_assert(OFF(Emitter,source)==44 && sizeof(void *)==4,"caller ABI");
f32 D_8009A220[65],D_800A5644,D_8009F740;
u64 D_800885B0;
"""
DRIVER = r"""
__attribute__((force_align_arg_pointer)) void _start(void){
    unsigned k,j;
    for(j=0;j<65;j++)D_8009A220[j]=flt(table[j]);
    D_800A5644=flt(DEGREE);D_8009F740=flt(RANDOM_SCALE);
    for(k=0;k<sizeof(rows)/sizeof(rows[0]);k++){
        const Row *r=&rows[k];
        TrailBounds151432BC b={r->fields[0],r->fields[1],r->fields[2],r->fields[3],r->fields[4],r->fields[5],{11,22,33,44},flt(r->a),171,r->flags};
        Emitter e={{0},&b};f32 out[6];
        for(j=0;j<6;j++)out[j]=flt(0xc4fafabe);
        D_800885B0=r->start;
        func_151432BC(&b,out+r->idx[0],out+r->idx[1],out+r->idx[2],out+r->idx[3]);
        for(j=0;j<4;j++)check(word(out[j])==r->o[j]);
        check(D_800885B0==r->finish && word(out[4])==0xc4fafabe && word(out[5])==0xc4fafabe);
        if(r->idx[0]==0 && r->idx[1]==2 && r->idx[2]==1 && r->idx[3]==3){
            for(j=0;j<6;j++)out[j]=flt(0xc4fafabe);
            D_800885B0=r->start;
            func_151A8F1C((u8*)&e,out,out+4,out+3);
            for(j=0;j<4;j++)check(word(out[j])==r->o[j]);
            check(D_800885B0==r->finish && word(out[4])==r->o[1] && word(out[5])==0xc4fafabe);
        }
    }
    done(0);
}
"""


def emit(v):
    return "{" + ",".join(hex(u) + "u" for u in v) + "}"


def driver():
    rows = []
    through = 0
    for x in cases():
        flags, i, t, j, k = x
        if k in [4, 5, 6] or flags & 3 == 2 and not -1 < F(floating(t) * getf(DATA, DEG)) < 2.0**32:
            continue
        m = fixture(x)
        out = OUTPUTS[k]
        sig, events, stores = reference(m, out)
        r = [0xC4FAFABE] * 4
        for _, p, n, v in stores:
            r[(p - Y) // 4] = v
        rows.append(
            "{{%s},0x%Xu,%d,0x%XULL,0x%XULL,%s,%s}"
            % (
                ",".join(map(str, INPUTS[i])),
                t,
                flags,
                seed(j),
                int.from_bytes(sig[2], "big"),
                emit(r),
                emit([(p - Y) // 4 for p in out]),
            )
        )
        through += k == 0
    src = (B / "conker/src/game_DAE50.c").read_text()
    randoms = "\n".join(
        src[src.index(n) : src.index("#endif", src.index(n))]
        for n in ("s32 func_150ADA20(void) {", "f32 func_150ADA68(void) {")
    )
    call = (B / "conker/src/game/generated_1D4E00.c").read_text()
    start = call.index("void func_151A8F1C(u8 *arg0,")
    call = call[start : call.index("\n}", start) + 2]
    return (
        COMMON
        + randoms
        + call
        + "\nstatic const u32 table[]="
        + emit([read(DATA, TAB + 4 * i) for i in range(65)])
        + ";\nstatic const Row rows[]={\n"
        + ",\n".join(rows)
        + "\n};\n"
        + DRIVER.replace("DEGREE", hex(read(DATA, DEG))).replace(
            "RANDOM_SCALE", hex(read(DATA, SCALE))
        ),
        len(rows),
        through,
    )


def execute_native():
    N = O / "native-v17"
    N.mkdir()
    s = (ROOT / "owner.c").read_text()
    types = s[
        s.index("/* Map trail positions") : s.index(
            "GameQueryRecord *func_151438D8", s.index("/* Map trail positions")
        )
    ]
    body = s[
        s.index("/* Sample the horizontal position") : s.index(
            "void func_151436B4", s.index("/* Sample the horizontal position")
        )
    ]
    trig = s[
        s.index("f32 func_151423D8(u8 arg0) {") : s.index(
            "void *func_15142444", s.index("f32 func_151423D8(u8 arg0) {")
        )
    ]
    d, n, t = driver()
    (N / "driver.c").write_text(H + types + d)
    decl = (
        "extern f32 D_8009A220[],D_800A5644;\ns32 func_150ADA20(void);\nf32 func_150ADA68(void);\n"
    )
    controls = {
        "exact": None,
        "flags": ("bounds->flags & 3", "bounds->flags & 1"),
        "rotation": ("tmp.axisAngle - 64", "tmp.axisAngle - 63"),
        "angle": ("bounds->angle * D_800A5644", "bounds->angle + D_800A5644"),
        "direction": ("zOffset -", "zOffset +"),
        "extent": ("func_150ADA68() * bounds->radiusX", "func_150ADA68() * bounds->radiusZ"),
        "height": ("tmp.centeredAngle - 64", "tmp.centeredAngle + 64"),
        "sign": ("extent * tmp.radialCos", "extent * -tmp.radialCos"),
        "bottom": (
            "bounds->height);\n        *bottom = bounds->y;\n        break;\n    case 0:",
            "bounds->height);\n        *bottom = bounds->z;\n        break;\n    case 0:",
        ),
    }

    def run(pair):
        name, change = pair
        f = N / (name + ".c")
        results = []
        if change:
            assert body.count(change[0]) == 1, change
        f.write_text(H + types + decl + trig + (body.replace(*change) if change else body))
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
            exe = N / (name + opt + ".exe")
            q = subprocess.run(
                flags + [str(f), str(N / "driver.c"), "-o", str(exe)],
                cwd=R,
                capture_output=True,
                text=True,
            )
            exe.with_suffix(".log").write_text(q.stdout + q.stderr)
            assert not q.returncode and not (q.stdout or q.stderr), (name, opt, q.stderr[:750])
            q = subprocess.run([str(exe)], capture_output=True, timeout=10)
            assert q.returncode == (42 if change else 0), (name, opt, q.returncode)
            results.append([name, opt, q.returncode])
        return results

    with ThreadPoolExecutor(max_workers=3) as pool:
        results = [row for group in pool.map(run, controls.items()) for row in group]
    r = dict(
        passed=True,
        vectors=n,
        direct=n * 3,
        actual_wrapper=t * 3,
        native_entries=(n + t) * 3,
        SDK32=True,
        UBSan_trap=True,
        strict_aliasing=True,
        actual_cosine=True,
        modeled_rng_from_if0=True,
        negative_controls=len(results) - 3,
        new_matching_credit=0,
        source_installed=False,
    )
    print(r)
    r["profiles"] = results
    (N / "result.json").write_text(json.dumps(r, indent=2) + "\n")


def main():
    original = resource.getrlimit(resource.RLIMIT_CORE)
    try:
        resource.setrlimit(resource.RLIMIT_CORE, (0, original[1]))
        execute_native()
    finally:
        resource.setrlimit(resource.RLIMIT_CORE, original)
