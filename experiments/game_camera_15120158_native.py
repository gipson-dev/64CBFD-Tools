"""Run an extracted camera source file against the retail replay on 32-bit x86."""

import sys, struct, subprocess as sp, tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
from tools.experiments.game_camera_15120158_guest import cases, vm, slot, rom
from tools.tests.test_game_projected_packet_draw import native_command


def main():
    source = Path(sys.argv[1]).read_text()
    header = (
        source.split("/* Set the camera transition")[0]
        + source[
            source.index("typedef struct {\n    u8 pad0[0x2C]") : source.index(
                "#pragma GLOBAL_ASM"
            )
        ]
    )
    fixture = (
        '#include "candidate.h"\nextern const u8 cases[];\n__asm__(".pushsection .rodata\\n.balign 4\\ncases: .incbin \\"cases.bin\\"\\n.popsection");\nstatic const u8 *cursor = cases;\nstatic void take(void *p, u32 n) {\n  for (u32 j = 0; j < n; j++)\n    ((u8 *)p)[j] = *cursor++;\n}\nstatic u32 next(void) {\n  u32 v;\n  take(&v, 4);\n  return v;\n}\nstatic void emit(void *p, u32 n) {\n  while (n) {\n    s32 rc = 4;\n    __asm__ volatile("int $0x80"\n                     : "+a"(rc)\n                     : "b"(1), "c"(p), "d"(n)\n                     : "memory");\n    if (rc <= 0)\n      __builtin_trap();\n    n -= rc;\n    p = (u8 *)p + rc;\n  }\n}\nstatic u32 logbuf[1024], pos;\nstatic void push(u32 v) {\n  if (pos >= 1024)\n    __builtin_trap();\n  logbuf[pos++] = v;\n}\n\n'
        + """
    u8 D_800D1940,D_800BE616;
    s32 D_800BE9E4;
    static u8 a[0xa00] __attribute__((aligned(16))),v[512] __attribute__((aligned(16))),actor[1024] __attribute__((aligned(16))),aux[512] __attribute__((aligned(16))),stick[4] __attribute__((aligned(4)));
    static f32 ground,delta;
    static u32 bits(f32 f){union {f32 f;u32 u;} x={f};return x.u;}
    static f32 fl(u32 i){union {u32 u;f32 f;} x={i};return x.f;}
    static u32 addr(void *p){
     u32 n=(u32)p;
     if(!n)return 0;
     if(n-(u32)a<sizeof(a))return n-(u32)a+0x80200000;
     if(n-(u32)actor<sizeof(actor))return n-(u32)actor+0x80210000;
     if(n-(u32)v<sizeof(v))return n-(u32)v+0x80220000;
     __builtin_trap();
    }
    f32 sqrtf(f32 f){__asm__("sqrtss %1,%0":"=x"(f):"x"(f));return f;}
    f32 fabsf(f32 f){return fl(bits(f)&0x7fffffff);}
    f32 sinf(f32 f){push(0x15047d60);push(bits(f));return fl(next());}
    f32 cosf(f32 f){push(0x15047c00);push(bits(f));return fl(next());}
    f32 func_15048A70(f32 f,f32 g){push(0x15048a70);push(bits(f));push(bits(g));return -delta;}
    void func_1510E7A4(void *p,s16 *q,f32 *r,void *s,void *t,void *u,f32 f,f32 g,f32 h,f32 i,s32 j,s32 k,f32 l,f32 m){
     push(0x1510e7a4);push(addr(p));push(addr(q));push(0);push(addr(s));push(addr(t));push(addr(u));push(bits(f));push(bits(g));push(bits(h));push(bits(i));push(j);push(k);push(bits(l));push(bits(m));*r=123.25f;*(f32*)s=ground;
    }
    void func_1506160C(struct127 *p,u8 b,u8 c,u8 e,u8 f){push(0x1506160c);push(addr(p));push(b);push(c);push(e);push(f);}
    void func_151C9BA0(struct108 *p,s32 t){push(0x151c9ba0);push(addr(p));push(t);}
    void func_150491EC(struct17 *p,struct17 *q,struct17 *r){push(0x150491ec);push(addr(p));push(addr(q));push(addr(r));}
    """
    )
    for n, t in zip(
        "151216F8 151C9ED4 15048758 151218C4 15123A54 1512E140 15125594".split(),
        [
            "u8",
            "void",
            "f32",
            "volatile ResetActor151218C4",
            "struct108",
            "void",
            "struct108",
        ],
    ):
        fixture += f"void func_{n}({t} *p){{push(0x{n});push(addr((void*)p));}}\n"
    for n in ["15049688", "150495B0"]:
        fixture += f"void func_{n}(f32 *p,f32 x,f32 *q,f32 b,f32 c,f32 e){{push(0x{n});push(addr(p));push(bits(x));push(addr(q));push(bits(b));push(bits(c));push(bits(e));*p=x;*q=1.25f;}}\n"
    for x in range(0xA338C, 0xA3408, 4):
        f = struct.unpack_from(">f", rom, x + 0x1A4AC0)[0]
        fixture += f"f32 D_{0x80000000+x:X}={f.hex()}f;\n"
    fixture += r"""
    __asm__(".text\n.global _start\n_start: andl $-16,%esp\ncall run\nud2");
    void run(void){
     u32 n=next();
     while(n--){
     take(a,sizeof(a));take(stick,4);
     for(u32 i=0;i<512;i++)v[i]=0;
     *(s16*)(v+18)=-32000;
     D_800D1940=next();D_800BE9E4=next();D_800BE616=next();ground=next();delta=next();
     *(f32*)(actor+64)=122.5f;*(u16*)(actor+122)=53432;*(f32*)(actor+384)=91;
     *(void**)(actor+0x31c)=aux;*(u16*)(aux+0x1a2)=0xc012;
     *(void**)(a+0x36c)=stick;*(void**)(a+0x3d0)=actor;*(void**)(a+0x3d4)=v;
     func_15120158((struct108*)a);
     *(u32*)(a+0x36c)=0x80230000;*(u32*)(a+0x3d0)=0x80210000;*(u32*)(a+0x3d4)=0x80220000;
     emit(logbuf,pos*4);pos=0;emit(a,sizeof(a));emit(v,512);emit(stick,4);
     }
     __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");
     __builtin_unreachable();
    }
    """

    def swap(buf, offsets, width=4):
        b = bytearray(buf)
        for k in offsets:
            b[k : k + width] = b[k : k + width][::-1]
        return b

    def cam(a):
        return swap(
            swap(a, [0x73C, 0x84A], 2),
            [
                0x84,
                0x134,
                0x13C,
                0x18C,
                0x190,
                0x194,
                0x198,
                *range(0x2BC, 0x310, 4),
                0x348,
                0x354,
                0x35C,
                0x360,
                0x36C,
                0x370,
                0x374,
                0x37C,
                0x39C,
                0x3D0,
                0x3D4,
                0x5F0,
                0x604,
                *range(0x740, 0x78C, 4),
                0x79C,
                0x7A0,
                0x7A4,
                0x7B4,
                0x7D0,
                0x7D4,
                0x8B4,
            ],
        )

    run, _ = vm(slot)
    data = bytearray(4)
    expected = []
    import math

    for case in cases():
        a, m, t, b, g, delta, s = case
        data += cam(a) + swap(s, [0], 2) + struct.pack("<5I", m, t, b, g, delta)
        events, out = run(case)
        row = bytearray()
        for e in events:
            if e[0] in (0x15047C00, 0x15047D60):
                arg = struct.unpack("<f", struct.pack("<I", e[1]))[0]
                data += struct.pack(
                    "<f", (math.cos if e[0] == 0x15047C00 else math.sin)(arg)
                )
            row += struct.pack("<%dI" % len(e), *e)
        row += (
            cam(out[:0xA00])
            + swap(
                swap(out[0xA00:0xC00], [18], 2), [*range(0x13C, 0x154, 4), 0x16C, 0x170]
            )
            + swap(out[-4:], [0], 2)
        )
        expected.append(row)
    struct.pack_into("<I", data, 0, len(expected))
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
