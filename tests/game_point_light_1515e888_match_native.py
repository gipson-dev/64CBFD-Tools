"""Exercise the selected C body with o32-sized SDK types and a traced base-color provider."""

from tools.tests.game_point_light_1515e888_match_qualify import *
from tools.tests.test_game_projected_packet_draw import native_command
from concurrent.futures import ThreadPoolExecutor
import resource

F = lambda x: struct.unpack(">f", struct.pack(">f", x))[0]


def vector(k):
    count = (
        (k & 255) if k < 256 else [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 129, 130, 131, 132][k % 16]
    )
    coord = (
        (k % 37 - 18, 5 - k % 13, k % 17 - 3),
        (-128, 512, 256),
        (32767, -32768, 24000),
        (0, 0, 0),
        (234, -82, 119),
        (1 << 30, -2147483648, 2147483647),
    )[k // 16 % 6]
    base = tuple((k * 17 + 13 * j + 24) & 255 for j in range(3))
    alias = k % 9 == 0
    lights = []
    for i in range(4):
        pt = [(-36, 73, -97), (0, 0, 9), (103, -25, 61), (-32768, 32767, -1)][i]
        rgb = tuple((k * 7 + j * 27 + i * 61) & 255 for j in range(3))
        power = [0, 1, 4, 19, 128, 255][(k + i) % 6]
        lights.append((pt, rgb, power))
    indices = [(k * 3 + 2 * i) % 5 for i in range(128)]
    return count, coord, base, alias, lights, indices


def output(v):
    count, pt, base, alias, lights, indices = v
    acc = list(map(float, base))
    for slot in indices[: max(0, (count & 127) - 1)]:
        if slot == 4:
            continue
        p, rgb, strength = lights[slot]
        if alias and not slot:
            rgb = base
        a, b, c = [F(F(x - F(y)) ** 2) for x, y in zip(p, pt)]
        dist = F(c + F(a + b))
        assert dist > 0
        factor = min(1.0, F(strength * 2048.0 / dist))
        acc = [F(v + F(factor * ch)) for v, ch in zip(acc, rgb)]
    return [min(255, int(v)) for v in acc]


COMMON = r"""
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int x){if(!x)done(42);}
_Static_assert(sizeof(void*)==4,"SDK32");
static u32 rows[][25]={ROWS};
static u32 *row;
static u8 *out;
static int calls;
static void func_1515E278(s32 x,s32 y,s32 z,s32 mask,u8 *rgb,s32 shade,u32 options){
    check((u32)x==row[0]&&(u32)y==row[1]&&(u32)z==row[2]&&mask==-19&&rgb==out&&shade==-88&&options==0x80000010u&&!calls++);
    for(int i=0;i<3;i++) rgb[i]=row[3+i];
}
"""
DRIVER = r"""
_Static_assert(__builtin_offsetof(PointLight1515E888,x)==14 && __builtin_offsetof(PointLight1515E888,strength)==47,"layout");
static PointLight1515E888 table[4];
u8 D_800D9E21;
u8 D_800D9E28[512] __attribute__((aligned(4)));
static u8 buf[5];
__attribute__((force_align_arg_pointer)) void _start(void){
    static const s16 pos[][3]={{-36,73,-97},{0,0,9},{103,-25,61},{-32768,32767,-1}};
    for(u32 k=0;k<sizeof(rows)/sizeof(rows[0]);k++){
        row=rows[k];D_800D9E21=k<256?k:((const u8[]){0,1,2,3,4,5,6,7,8,9,10,11,129,130,131,132})[k%16];
        for(int i=0;i<4;i++){
            table[i].x=pos[i][0];table[i].y=pos[i][1];table[i].z=pos[i][2];
            for(int c=0;c<3;c++)table[i].color[c]=row[6+i*4+c];
            table[i].strength=row[9+i*4];
        }
        for(int i=0;i<128;i++){
            u32 slot=(k*3+2*i)%5;
            ((PointLight1515E888**)D_800D9E28)[i]=slot==4?0:table+slot;
        }
        calls=0;buf[0]=81;buf[4]=25;out=(k%9?buf+1:table[0].color);
        func_1515E888(k,row[0],row[1],row[2],-19,out,-88,0x80000010u);
        check(calls==1&&buf[0]==81&&buf[4]==25);
        for(int j=0;j<3;j++)check(out[j]==row[22+j]);
    }
    done(0);
}
"""


def run_native(name):
    d = O / name
    d.mkdir(exist_ok=True)
    assert not (d / "result.json").exists()
    vs = []
    for k in range(576):
        v = vector(k)
        _, coord, base, _, lights, _ = v
        vals = [*coord, *base, *[z for _, rgb, p in lights for z in (*rgb, p)], *output(v)]
        assert len(vals) == 25
        vs.append("{" + ",".join(hex(x & 0xFFFFFFFF) + "u" for x in vals) + "}")
    common = COMMON.replace("ROWS", ",\n".join(vs))
    driver = DRIVER
    body = (O / "candidate-v7.c").read_text()
    assert body.strip() in (O / "selected-v7.c").read_text()
    changes = {
        "ok": None,
        "count": ("i < count - 1", "i < count"),
        "limit": ("0x7F", "0x3F"),
        "weight": ("2048.0f", "1024.0f"),
        "dx": ("position[0] - x", "position[0] + x"),
        "dy": ("position[1] - y", "position[1] - x"),
        "z": ("lightZ - z", "lightZ + z"),
        "clamp": ("weight = 1.0f;", "weight = 0.5f;"),
        "red": ("color[0] +=", "color[1] +="),
        "blue": ("weight * light->color[2]", "weight * light->color[1]"),
        "forward": ("rgb, shade, options);", "rgb, 0, options);"),
        "saturation": ("value = 255;", "value = 254;"),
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
        all_count_bytes=True,
        aliased_output=True,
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
