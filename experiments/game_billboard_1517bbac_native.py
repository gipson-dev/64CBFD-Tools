"""Compare the extracted C routine against US guest replay. Pass source path and case count."""

from pathlib import Path
import struct, sys, subprocess as sp, tempfile, re, json
from tools.experiments.game_billboard_1517bbac_guest import vm, slot, rom

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from tools.tests.test_game_projected_packet_draw import native_command


def main():
    src = Path(sys.argv[1]).read_text().split("/* Process present")[0]
    header = (
        src[: src.index("/* Advance the wrapped")]
        + src[src.index("extern PositionRecord1A89B0 *D_800DDD18;") :]
    )
    header = re.sub(r"^extern .*;\n", "", header, flags=re.M)
    parts = header.split("/* Partition")
    defs = parts[1].split("extern")[0] if False else ""
    start = header.index("/* Consume pending")
    order = header.index("/* Partition")
    defs = header[start : header.index("#define REC")]
    header = header[:order] + defs + """
    static u8 buf[0x900] __attribute__((aligned(16)));
    static PositionRecord1A89B0 records[16];
    static Vtx vertices[64];
    static s32 D_8008CEB4, D_800BE9E4;
    static u8 D_800BE9C0,D_800BEAC0;
    static f32 D_800A7240,D_800A7244;
    static PositionTexture D_80095CE0[2];
    static u16 D_80095CE2[6];
    static PositionRule D_8008CF00[1][8];
    static PositionHandler D_8008CEBC[1];
    #define D_800DDD18 records
    #define D_800DD472 D_800DD470[1]
    #define D_800DD474 D_800DD470[2]
    """
    for n, t in [
        ("D470", "s16"),
        ("D478", "ResourceDestination1A89B0"),
        ("DA90", "ResourceSlot"),
        ("DB80", "u8"),
        ("DBC0", "u8"),
        ("DBD0", "u8"),
        ("DBE0", "u8"),
        ("DBF0", "u8"),
        ("DC04", "*u32"),
        ("DC08", "*u32"),
        ("DC10", "u8"),
        ("DC40", "u32"),
        ("DC80", "u8"),
        ("DC90", "s16"),
        ("DD0C", "*u32"),
        ("DD10", "Vtx *"),
        ("DD20", "*s32"),
        ("DD58", "*u32"),
    ]:
        header += f"#define D_800D{n} ({'*' if t.startswith('*') else ''}({t.lstrip('*')} *)(buf+{int(n,16)-0xd470}))\n"
    header += src[order:order] if False else parts[0][:0]
    clean = re.sub(r"^extern .*;\n", "", src, flags=re.M)
    clean = clean.replace("&D_800DD478", "D_800DD478")
    header += (
        clean[clean.index("/* Partition") : clean.index("/* Consume pending")]
        + clean[clean.index("#define REC") :]
    )
    fixture = (
        '#include "candidate.h"\nextern const u8 cases[];\n__asm__(".pushsection .rodata\\n.balign 4\\ncases: .incbin \\"cases.bin\\"\\n.popsection");\nstatic const u8 *cursor = cases;\nstatic void take(void *p, u32 n) {\n  for (u32 j = 0; j < n; j++)\n    ((u8 *)p)[j] = *cursor++;\n}\nstatic u32 next(void) {\n  u32 v;\n  take(&v, 4);\n  return v;\n}\nstatic void emit(void *p, u32 n) {\n  while (n) {\n    s32 rc = 4;\n    __asm__ volatile("int $0x80"\n                     : "+a"(rc)\n                     : "b"(1), "c"(p), "d"(n)\n                     : "memory");\n    if (rc <= 0)\n      __builtin_trap();\n    n -= rc;\n    p = (u8 *)p + rc;\n  }\n}\nstatic u32 logbuf[1024], pos;\nstatic void push(u32 v) {\n  if (pos >= 1024)\n    __builtin_trap();\n  logbuf[pos++] = v;\n}\n\n'
        + r"""
    _Static_assert(sizeof(PositionRecord1A89B0)==14,"position");
    _Static_assert(sizeof(ResourceDestination1A89B0)==104,"dest");
    static f32 fl(u32 i){union {u32 u;f32 f;} x={i};return x.f;}
    static u32 bits(f32 f){union {u32 u;f32 f;} x={.f=f};return x.u;}
    static void check(u32 n){if(next()!=n)__builtin_trap();}
    s32 allocate_memory(s32 x,s32 b,s32 c,s32 e){
     check(0x10003c40);check(x);check(b);check(c);check(e);return next()?(s32)vertices:0;
    }
    s32 func_150AD9A0(s32 x,s32 y,s32 z){
     check(0x150ad9a0);check(x);check(y);check(z);return next();
    }
    s32 func_10003C6C(s32 x,s32 b,s32 c,s32 e,s32 f){
     check(0x10003c6c);check(x);check(b);check(c);check(e);check(f);return next();
    }
    s32 func_10004514(s32 x,void *p,u32 n,s32 b){check(0x10004514);check(x);check((u32)p);check(n);check(b);return next();}
    void func_10004074(void *p){check(0x10004074);check((u32)p);check(0);}
    void func_100043B4(s32 *p,u32 n){check(0x100043b4);check((u32)p);check(n);check(0);}
    void func_15170500(s16 x,s32 y,s16 z,s32 b,s32 c,u8 e,s32 f){
     check(0x15170500);check(x);check(y);check(z);check(b);check(c);check(e);check(f);check(0);
    }
    s32 func_151EF610(void){check(0x151ef610);return next();}
    f32 cosf(f32 x){check(0x15047c00);check(bits(x));return fl(next());}
    f32 sinf(f32 x){check(0x15047d60);check(bits(x));return fl(next());}
    s32 updateCenter(PositionRecord1A89B0 *r,s16 *out,s32 *frame,u8 *alpha){
     check(0x151ff000);check((u32)r-(u32)records+0x80200000);check((u32)out-(u32)vertices+0x80300000);
     check(*frame);check((u32)alpha-(u32)vertices+0x80300000);
     for(int i=0;i<3;i++)out[i]=r->position[i];
     *frame=512;*alpha=79;return next();
    }
    __asm__(".text\n.global _start\n_start: andl $-16,%esp\ncall run\nud2");
    void run(void){
     u32 total=next();
     D_800A7240=fl(next());D_800A7244=fl(next());
     for(int i=0;i<2;i++){D_80095CE0[i].frames=next();D_80095CE2[i*5]=D_80095CE0[i].size=next();}
     for(u32 i=0;i<total;i++){
      take(buf,sizeof(buf));take(records,D_800DDD20*14);
      for(u32 k=0;k<sizeof(vertices);k++)((u8*)vertices)[k]=205;
      s32 x=next(),y=next(),z=next(),radius=next();
      f32 angle=fl(next());s32 vx=next(),vy=next(),vz=next();
      D_8008CEB4=next();D_800BE9C0=next();D_800BEAC0=next();D_800BE9E4=next();
      D_8008CEBC[0].update=(i%4)?updateCenter:0;
      func_1517BBAC(x,y,z,radius,angle,vx,vy,vz);
      check(0xface1234);
      if(D_800DDD10[D_800BE9C0]) D_800DDD10[D_800BE9C0]=(Vtx*)0x80300000;
      emit(buf,sizeof(buf));emit(records,D_800DDD20*14);emit(vertices,sizeof(vertices));emit(&D_8008CEB4,4);
     }
     __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");
     __builtin_unreachable();
    }
    """
    )

    def swap(b, k, n=2):
        b[k : k + n] = b[k : k + n][::-1]

    def conv(buf):
        b = bytearray(buf)
        for k in [0, 2, 4, *range(0x710, 0x74C, 2), *range(0x820, 0x898, 2)]:
            swap(b, k)
        for k in [
            *range(8, 0x620, 4),
            *range(0x794, 0x79C, 4),
            *range(0x7D0, 0x80C, 4),
            *range(0x89C, 0x8B4, 4),
            0x8E8,
        ]:
            swap(b, k, 4)
        for j in range(15):
            for k in [0, 4, 8]:
                swap(b, 0x620 + j * 16 + k, 4)
        return b

    def rec(b):
        b = bytearray(b)
        for i in range(0, len(b), 14):
            for k in (0, 2, 4):
                swap(b, i + k)
        return b

    def vertices(b):
        b = bytearray(b)
        for i in range(0, len(b), 16):
            for k in range(0, 12, 2):
                swap(b, i + k)
        return b

    run, _ = vm(slot)
    N = int(sys.argv[2])
    data = bytearray(struct.pack("<I", N))
    for off in (0xA7240, 0xA7244):
        data += rom[off + 0x1A4AC0 : off + 0x1A4AC4][::-1]
    for k in [0, 10]:
        data += struct.pack(
            "<II", *struct.unpack_from(">BH", rom, 0x95CE1 + 0x1A4AC0 + k)
        )
    expected = []
    for i in range(N):
        events, out = run(i)
        buf, records, args, sort, bank, pause, tick = run.snapshot
        data += (
            conv(buf)
            + rec(records)
            + struct.pack("<iiiifiii", *args)
            + sort[::-1]
            + struct.pack("<II", bank[0], pause[0])
            + tick[::-1]
        )
        for e in events:
            if e[0] != 0x1517B89C:
                data += struct.pack("<%dI" % len(e), *e)
        data += struct.pack("<I", 0xFACE1234)
        expected.append(
            conv(out[:2304])
            + rec(out[2304:-1028])
            + vertices(out[-1028:-4])
            + out[-4:][::-1]
        )
    with tempfile.TemporaryDirectory() as folder:
        p = Path(folder)
        (p / "fixture.c").write_text(fixture)
        (p / "candidate.h").write_text(header)
        (p / "cases.bin").write_bytes(data)
        for opt in ["-O0", "-O2"]:
            cmd = [
                str(root / v) if v.startswith("conker/") else v
                for v in native_command(opt)
            ]
            cmd += [
                "-I.",
                "-fno-strict-aliasing",
                "-Wno-unused-variable",
                "-Wno-sign-compare",
                "-Wno-unused-function",
                "-fno-builtin",
                "-fno-math-errno",
                "fixture.c",
                "-o",
                "native",
            ]
            sp.run(cmd, cwd=p, check=True)
            q = sp.run([p / "native"], cwd=p, capture_output=True)
            off = 0
            for i, row in enumerate(expected):
                out = q.stdout[off : off + len(row)]
                if row != out:
                    k = next(
                        (k for k, (x, y) in enumerate(zip(row, out)) if x != y),
                        len(out),
                    )
                    raise ValueError(
                        (
                            opt,
                            i,
                            k,
                            row[k : k + 8].hex(),
                            out[k : k + 8].hex(),
                            q.returncode,
                        )
                    )
                off += len(row)
            assert not q.returncode and off == len(q.stdout)
            print(opt, len(expected), off)


if __name__ == "__main__":
    main()
