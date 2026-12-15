"""Exercise the selected C body with o32-sized SDK types and a traced transform provider."""

from tools.tests.game_light_packet_1515ec78_match_qualify import *
from tools.tests.test_game_projected_packet_draw import native_command
from concurrent.futures import ThreadPoolExecutor
import resource

F = lambda x: struct.unpack(">f", struct.pack(">f", x))[0]
import math


def signed(x, n=32):
    return (x + (1 << (n - 1))) % (1 << n) - (1 << (n - 1))


def vector(k):
    view = k % 4
    flags = [0, 2, 1, 0x80000002, 0xFFFFFFFF, 0xFFFFFFFD, 3, 2][(k // 4) % 8]
    indirect = k // 32 % 2
    floats = [-513.875, 267.625, -1.25] if k % 7 else [64102.75, -65536.25, 8192.5]
    pos = (
        list(map(int, floats))
        if indirect
        else [k % 65535 - 267, 32767 if k % 5 else -32768, 17 - k % 31]
    )
    point = [
        pos,
        [2147483647, -2147483648, 0],
        [pos[0] + 1, pos[1], pos[2]],
        [-47, 88, 375],
        [0, 0, 0],
    ][k // 8 % 5]
    matrix = [1, 0.5, 0, 0, 0, -1, 2, 0, 0.25, 0, 1, 0, view + 0.5, -7.875, 245.75, 1]
    valid = (k * 73 + k // 4 + 5) & 255
    return view, flags, indirect, floats, pos, point, matrix, valid


def output(v):
    view, flags, indirect, floats, pos, point, m, valid = v
    d = [F(signed(x - y)) for x, y in zip(pos, point)]
    a, b, c = [F(t * t) for t in d]
    norm = F(math.sqrt(F(F(a + b) + c)))
    direction = (
        [0, 0, 127]
        if not flags & 2
        else [127, 0, 0]
        if not norm
        else [int(F(q * F(127 / norm))) for q in d]
    )
    vals = []
    for j in range(3):
        x, y, z = [F(F(p) * m[l * 4 + j]) for l, p in enumerate(pos)]
        vals.append(signed(int(F(F(x + y) + F(z + m[12 + j]))), 16))
    hit = bool(valid & (1 << view))
    if hit:
        vals = [signed(100 * view + 7 * j - 29, 16) for j in range(3)]
    return hit, direction, vals


COMMON = r"""
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int x){if(!x)done(42);}
_Static_assert(sizeof(void*)==4,"SDK32");
static u32 rows[][17]={ROWS};
static u32 *row;
static int calls;
f32 sqrtf(f32 v){__asm__("sqrtss %0,%0":"+x"(v));return v;}
"""
DRIVER = r"""
_Static_assert(__builtin_offsetof(PacketLight1515EC78,x)==14 && __builtin_offsetof(PacketLight1515EC78,cache)==20 && __builtin_offsetof(PacketLight1515EC78,strength)==47 && __builtin_offsetof(PacketLight1515EC78,validViews)==48,"layout");
u8 D_800D9C10[256] __attribute__((aligned(4)));
static PacketLight1515EC78 light;
static u8 buf[52] __attribute__((aligned(4)));
static f32 coords[3];
void func_150A7960(f32 *m, f32 x, f32 y, f32 z, f32 *a, f32 *b, f32 *c){
    check(m==(f32 *)(D_800D9C10+row[0]*64) && !calls++ && x==(s32)row[4] && y==(s32)row[5] && z==(s32)row[6]);
    *a=(x+z*.25f)+(row[0]+.5f);
    *b=(x*.5f-y)-7.875f;
    *c=y*2+(z+245.75f);
}
__attribute__((force_align_arg_pointer)) void _start(void){
    for(u32 k=0;k<sizeof(rows)/sizeof(rows[0]);k++){
        row=rows[k];calls=0;
        u32 v=row[0],addr=(u32)coords;
        for(int j=0;j<3;j++){
            coords[j]=(s32)row[4+j]+((s32)row[4+j]<0?-.25f:.25f);
            light.color[j]=29*k+87*j;
            for(int l=0;l<4;l++)light.cache[l][j]=100*l+7*j-29;
        }
        light.x=row[2]?-32768:(s32)row[4];
        light.y=row[2]?addr>>16:row[5];light.z=row[2]?addr:row[6];
        light.validViews=row[3];light.strength=k;
        for(int n=0;n<52;n++)buf[n]=0xba;
        u8 *out=buf+2;
        func_1515EC78(&light,v,out,row[7],row[8],row[9],row[1]);
        check(calls==!row[10]&&light.validViews==(row[3]|(1<<v))&&out[12]==(u8)k);
        for(int j=0;j<3;j++){
            check(out[j]==(u8)(29*k+87*j)&&out[4+j]==out[j]&&out[8+j]==(u8)row[11+j]);
            for(int l=0;l<4;l++)check(light.cache[l][j]==((u32)l==v?(s32)row[14+j]:100*l+7*j-29));
            check(((s16 *)(out+32))[j]==(s32)row[14+j]&&((s16 *)(out+40))[j]==(s32)row[14+j]);
        }
        for(int n=-2;n<50;n++)if(n<0||n==3||n==7||n==11||(n>12&&n<32)||n==38||n==39||n>=46)check(out[n]==0xba);
    }
    done(0);
}
"""


def run_native(name):
    d = O / name
    d.mkdir(exist_ok=True)
    assert not (d / "result.json").exists()
    vs = []
    for k in range(512):
        v = vector(k)
        view, flags, indir, floats, pos, point, matrix, valid = v
        hit, direction, vals = output(v)
        vals = [view, flags, indir, valid, *pos, *point, int(hit), *direction, *vals]
        assert len(vals) == 17
        vs.append("{" + ",".join(hex(x & 0xFFFFFFFF) + "u" for x in vals) + "}")
    common = COMMON.replace("ROWS", ",\n".join(vs))
    driver = DRIVER
    body = (O / "candidate-v7.c").read_text()
    assert body.strip() in (O / "selected-v7.c").read_text()
    changes = {
        "ok": None,
        "flag": ("flags & 2", "flags & 1"),
        "scale": ("127.0f / length", "126.0f / length"),
        "zero": ("dx = 127.0f", "dx = 0.0f"),
        "fallback": ("direction[2] = 127", "direction[2] = 0"),
        "mask": ("1 << view", "2 << view"),
        "cache": ("cache[view][1] = position[1]", "cache[view][1] = position[0]"),
        "pos": ("coords[2];", "coords[1];"),
        "dir": (" - (u32)y", " - (u32)x"),
        "matrix": ("view * 64", "view * 32"),
        "valid": ("validViews |= i", "validViews = i"),
        "dup": ("0x28", "0x26"),
        "color": ("4 + i", "5 + i"),
        "strength": ("packet[0xC]", "packet[0xD]"),
    }

    def test(arg):
        n, change = arg
        src = body.replace(*change) if change else body
        assert not change or src != body
        p = d / (n + ".c")
        p.write_text('#include <ultra64.h>\n#include "structs.h"\n' + common + src + driver)
        result = []
        for opt in ["-O0", "-O2", "-O3"]:
            flags = (
                native_command(opt)
                + [
                    "-fno-strict-aliasing",
                    "-Wno-unused-variable",
                    "-Werror=lto-type-mismatch",
                    "-fno-builtin",
                    "-fno-math-errno",
                ]
                + (["-flto"] if opt != "-O0" else [])
            )
            exe = d / (n + opt + ".exe")
            q = subprocess.run(
                flags + [str(p), "-o", str(exe)], cwd=R, capture_output=True, text=True
            )
            exe.with_suffix(".log").write_text(q.stdout + q.stderr)
            assert q.returncode == 0 and not (q.stdout or q.stderr), (n, opt, q.stderr[:720])
            q = subprocess.run([str(exe)], capture_output=True, timeout=10)
            assert q.returncode == (42 if change else 0), (n, opt, q.returncode)
            result.append([n, opt, q.returncode])
        return result

    jobs = list(changes.items())
    r = test(jobs[0])
    print("Passed all SDK32 profiles", flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        r.extend(v for group in pool.map(test, jobs[1:]) for v in group)
    result = dict(
        passed=True,
        profiles=3,
        vectors=len(vs),
        total=len(vs) * 3,
        controls=len(r) - 3,
        views=4,
        direct_and_indirect=True,
        wrapped_differences=True,
        provider="modeled",
        source_installed=False,
        new_matching_credit=0,
    )
    print(result)
    result["checks"] = r
    (d / "result.json").write_text(json.dumps(result, indent=2) + "\n")


def main():
    original = resource.getrlimit(resource.RLIMIT_CORE)
    try:
        resource.setrlimit(resource.RLIMIT_CORE, (0, original[1]))
        run_native("sdk-v11")
    finally:
        resource.setrlimit(resource.RLIMIT_CORE, original)
