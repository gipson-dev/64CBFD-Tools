"""SDK32 checks of all three real C callbacks, both dispatchers, wrap and priority."""

from tools.tests.game_color_callbacks_1515f338_match_qualify import *
from tools.tests.test_game_projected_packet_draw import native_command
from concurrent.futures import ThreadPoolExecutor
import resource

F = lambda x: struct.unpack(">f", struct.pack(">f", x))[0]
bits = lambda x: struct.unpack(">I", struct.pack(">f", x))[0]
elf = (B / "conker/build/conker.us.elf").read_bytes()


def fl(v):
    at = elf_slot_offset(elf, v, 4)
    return struct.unpack_from(">f", elf, at)[0]


RATE = fl(0x800A6530)
FULL = fl(0x800A56A4)
assert bits(RATE) == 0x3D916873 and 6.28 < FULL < 6.29


def rows():
    for j in range(3):
        for k in range(192):
            wave = [-1.0, -0.5, 0.0, 0.25, 0.75, 1.0][k % 6]
            phase = [0.0, FULL, -0.01, FULL - 0.01, -FULL, FULL * 2][k // 6 % 6]
            tick = [0.0, 0.25, 1.0, -1.0, 2.5][k % 5]
            dest = [
                [97.0, 96.0, 98.0],
                [229.0, 253.0, 160.0],
                [F(F(wave * a) + b) for a, b in ((29.5, 127.5), (71.0, 109.0), (26.0, 26.0))],
            ][j]
            start = [
                F(v if k >> i & 1 else (0.0, 255.0, 33.75, 256.0, 1024.5, 1.125)[(k // 3 + i) % 6])
                for i, v in enumerate(dest)
            ]
            src = [(k * 17 + 79 * i + 11) & 255 for i in range(3)]
            priority = [0, 0, 1, 255][k // 8 % 4]
            new = [F(x + F(F(y - x) * 0.5)) if x != y else x for x, y in zip(start, dest)]
            out = [
                (int(new[i]) & 255) if not priority and start[i] != dest[i] else src[i]
                for i in range(3)
            ]
            phase = F(phase)
            next_phase = phase
            if j == 2:
                next_phase = F(phase + F(RATE * tick))
                while next_phase > FULL:
                    next_phase = F(next_phase - FULL)
                while next_phase < 0:
                    next_phase = F(next_phase + FULL)
            vals = [
                j,
                *map(bits, start),
                *src,
                priority,
                bits(wave),
                bits(phase),
                bits(tick),
                *map(bits, new),
                *out,
                bits(next_phase),
            ]
            yield "{" + ",".join(hex(v) + "u" for v in vals) + "}"


COMMON = r"""
static void done(s32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static void check(int x){if(!x)done(42);}
_Static_assert(sizeof(void*)==4,"SDK32");
typedef union {f32 f; u32 u;} Float;
static f32 val(u32 n){Float a={.u=n};return a.f;}
static u32 bits(f32 f){Float a={.f=f};return a.u;}
static u32 calls;
static f32 sineSample, atPhase;
f32 sinf(f32 p){check(bits(p)==bits(atPhase));calls++;return sineSample;}
u8 D_800DCD20[4],D_800DCD27;
s32 D_800DCD7C;
f32 D_800DCD94,D_800DCD98,D_800DCD9C,D_800DCDA0,D_800A6530,D_800BE9A4,D_800A56A4;
void (*D_8008B090[12])();
void (*D_8008B0C0[3])(u8 *,u8 *);
"""
DRIVER = r"""
static const u32 rows[][18]={ROWS};
static u8 actor[64];
static s32 settings[8];
static int observed;
static void observe(u8 *a,u8 *s){check(a==actor&&s==(u8 *)settings);observed++;}
__attribute__((force_align_arg_pointer)) void _start(void){
    D_800A6530=val(RATE_BITS);
    D_800A56A4=val(FULL_BITS);
    D_8008B090[1]=func_1515F2E8;
    actor[59]=1;settings[6]=1;
    for(int j=0;j<3;j++){
        D_8008B0C0[j]=observe;settings[7]=j;func_1515F270(actor,(u8 *)settings);
        check(observed==j+1);
    }
    D_8008B0C0[0]=func_1515F338;
    D_8008B0C0[1]=func_1515F5C4;
    D_8008B0C0[2]=func_1515F850;
    for(u32 i=0;i<sizeof(rows)/sizeof(rows[0]);i++)for(int path=0;path<11;path++){
        const u32 *r=rows[i];int yes=path<=2;
        actor[59]=path==3?0:path==4?2:1;
        settings[7]=path==5?-1:path==6?3:path==7?2147483647:(s32)r[0];
        settings[6]=path==8?-1:path==9?12:path==10?10:1;
        D_800DCD94=val(r[1]);D_800DCD98=val(r[2]);D_800DCD9C=val(r[3]);
        for(int t=0;t<3;t++)D_800DCD20[t]=r[t+4];
        D_800DCD20[3]=0xac;D_800DCD27=r[7];D_800DCD7C=-11;
        sineSample=val(r[8]);atPhase=D_800DCDA0=val(r[9]);D_800BE9A4=val(r[10]);calls=0;
        if(!path)D_8008B0C0[r[0]](actor,(u8 *)settings);
        else if(path==1)func_1515F2E8(actor,(u8 *)settings);
        else func_1515F270(actor,(u8 *)settings);
        check(bits(D_800DCD94)==r[yes?11:1]&&bits(D_800DCD98)==r[yes?12:2]&&bits(D_800DCD9C)==r[yes?13:3]);
        check(bits(D_800DCDA0)==r[yes?17:9]&&calls==(yes&&r[0]==2));
        check(D_800DCD7C==((yes&&!r[7])?1:-11)&&D_800DCD27==r[7]&&D_800DCD20[3]==0xac);
        for(int t=0;t<3;t++)check(D_800DCD20[t]==r[t+(yes?14:4)]);
    }
    done(0);
}
"""


def run_native(folder):
    d = O / folder
    d.mkdir()
    s = (O / "selected-v7.c").read_text()
    assert (
        sha(O / "selected-v7.c") == json.loads((O / "qual-v9.json").read_bytes())["source_SHA256"]
    )
    provider = (B / "conker/src/game_16EE20.c").read_text()

    def fn(text, n):
        a = text.index(n + "(")
        a = text.rfind("\n", 0, a) + 1
        return text[a : text.index("\n}", a) + 2] + "\n"

    wrap = provider[provider.index("f32 func_15144B68(f32 arg0) {") :]
    body = (
        fn(wrap, "func_15144B68")
        + fn(s, "func_1515D4D4")
        + fn(s, "func_1515F270")
        + fn(s, "func_1515F2E8")
        + s[
            s.index("extern f32 D_800DCD94") : s.index(
                '#pragma GLOBAL_ASM("asm/nonmatchings/game_18A8F0/func_1515FB70.s")'
            )
        ]
    )
    vs = list(rows())
    assert len(vs) == 576
    driver = (
        DRIVER.replace("ROWS", ",\n".join(vs))
        .replace("RATE_BITS", hex(bits(RATE)))
        .replace("FULL_BITS", hex(bits(FULL)))
    )
    changes = {
        "ok": None,
        "priority": ("red, green, blue, 0", "red, green, blue, 1"),
        "compare": (">= D_800DCD27", "> D_800DCD27"),
        "channels": ("red, green, blue, 0", "green, red, blue, 0"),
        "mask": ("0x3B) == 1", "0x3B) != 0"),
        "forward": ("D_8008B0C0[idx](arg0, arg1)", "D_8008B0C0[idx](arg1, arg0)"),
        "skip": ("!= 97.0f", "< 97.0f"),
        "fraction": ("* 0.5f", "* 0.25f"),
        "second": ("253.0f", "252.0f"),
        "wave": ("29.5f", "29.0f"),
        "phase": ("D_800A6530 * D_800BE9A4", "D_800A6530 + D_800BE9A4"),
        "wrap": ("D_800A56A4 < ret", "D_800A56A4 <= ret"),
        "gate": ("idx < 3", "idx < 2"),
    }

    def test(arg):
        n, change = arg
        src = body.replace(*change) if change else body
        assert not change or src != body
        p = d / (n + ".c")
        p.write_text('#include <ultra64.h>\n#include "structs.h"\n' + COMMON + src + driver)
        result = []
        for opt in ["-O0", "-O2", "-O3"]:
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
        paths=11,
        total=len(vs) * 33,
        successful_paths=len(vs) * 9,
        blocked_paths=len(vs) * 24,
        controls=len(r) - 3,
        dispatch_probe=9,
        actual_dispatchers=2,
        actual_setter=True,
        actual_phase_wrap=True,
        modeled_sine=True,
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
