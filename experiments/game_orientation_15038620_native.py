"""Replay US helper results through extracted actor orientation C. Pass source path and case count."""

from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root))
import sys, tempfile, subprocess as sp, struct
from tools.experiments.game_orientation_15038620_guest import vm, slot


from tools.tests.test_game_projected_packet_draw import native_command


def main():
    src = Path(sys.argv[1]).read_text()
    header = """#include <ultra64.h>
    #include "structs.h"
    u8 D_800CC2D0[0x658] __attribute__((aligned(16)));
    u8 D_800C3E78,D_800C3FFA,D_800C35EA[2];
    f32 D_800C3FD0[3];
    void func_15038468(f32 *,f32 *,f32,f32,f32,s32);
    void func_150A7A48(f32 [4][4],f32 [4][4],f32 [4][4]);
    f32 sqrtf(f32);
    #define bcopy copy64
    void copy64(void*,void*,s32);
    """ + src[
        src.index(
            "typedef struct {\n    u8 *object;\n    u8 retained04[0x328];"
        ) : src.index("#undef AIM_MATRICES")
    ].replace(
        "extern ", ""
    ).replace(
        "D_800CC5E8[]", "D_800CC5E8[2]"
    ).replace(
        "D_800981A0[][4]", "D_800981A0[3][4]"
    )
    fixture = (
        '#include "candidate.h"\nextern const u8 cases[];\n__asm__(".pushsection .rodata\\n.balign 4\\ncases: .incbin \\"cases.bin\\"\\n.popsection");\nstatic const u8 *cursor = cases;\nstatic void take(void *p, u32 n) {\n  for (u32 j = 0; j < n; j++)\n    ((u8 *)p)[j] = *cursor++;\n}\nstatic u32 next(void) {\n  u32 v;\n  take(&v, 4);\n  return v;\n}\n'
        + 'static void check(u32 v){if(next()!=v)__builtin_trap();}\nstatic u32 word(f32 v){union{f32 f;u32 u;}x;x.f=v;return x.u;}\nstatic f32 val(void){union{f32 f;u32 u;}x;x.u=next();return x.f;}\nstatic void verify(void*p,int n){for(int i=0;i<n;i++)check(((u32*)p)[i]);}\nf32 fabsf(f32 x){return __builtin_fabsf(x);}\nf32 sqrtf(f32 x){__asm__("sqrtss %1,%0":"=x"(x):"x"(x));return x;}\ns32 func_15021DB8(f32*a,f32*b,f32*c,f32*f,s32 i,s32 g){\n check(0x15021db8);verify(f,3);check(i);check(g);s32 ok=next();*a=val();*b=val();*c=val();return ok;\n}\nf32*func_15039ED0(s32 m,f32*a,f32*b,f32*c,f32*d,f32 y,f32 p,s32 i,s32 s){\n check(0x15039ed0);check(m);verify(a,1);verify(b,1);check(c!=0);check(d!=0);check(word(y));check(word(p));check(i);check(s);\n if(c)*c=*a;if(d)*d=*b;*a=val();*b=val();return 0;\n}\nvoid func_15038468(f32*a,f32*b,f32 x,f32 y,f32 z,s32 i){check(0x15038468);check(word(x));check(word(y));check(word(z));check(i);*a=val();*b=val();}\nvoid func_150A8050(f32 a[4][4],f32 x,f32 y,f32 z){check(0x150a8050);check(word(x));check(word(y));check(word(z));take(a,64);}\nvoid func_150A7A48(f32 a[4][4],f32 b[4][4],f32 c[4][4]){check(0x150a7a48);verify(a,16);verify(b,16);take(c,64);}\nvoid func_15049CB8(f32 a[4][4],f32*b){check(0x15049cb8);verify(a,16);take(b,16);}\nvoid func_15049C40(f32*a,f32*b){check(0x15049c40);verify(a,4);verify(b,4);take(a,16);take(b,16);}\nvoid func_15049EDC(f32*a,f32*b,f32 w,f32*c){check(0x15049edc);verify(a,4);verify(b,4);check(word(w));take(c,16);}\nvoid func_1504A140(f32*a,f32*b){check(0x1504a140);verify(a,4);take(b,64);}\nvoid copy64(void*a,void*b,s32 n){check(0x10023a10);if(n!=64)__builtin_trap();verify(a,16);for(int i=0;i<n;i++)((u8*)b)[i]=((u8*)a)[i];}\n__asm__(".text\\n.global _start\\n_start: andl $-16,%esp\\ncall run\\nud2");\nvoid run(void){\n static OrientationMatrix mat[2];\n static OrientationState st;\n static s32 obj[16];\n static f32 focus[3];\n u32 n=next();\n for(u32 k=0;k<n;k++){\n  u32 a[13];take(a,52);\n  D_800C3E78=a[3];u8 *actor=D_800CC2D0+a[3]*0x32c;\n  D_800C3FFA=next();D_800BEAC0=next();D_800BEA0C=next();D_800BE9B4=next();D_800C35EA[0]=next();actor[0x2fb]=next();D_800BE9E4=next();\n  *(OrientationState**)(actor+0x324)=next()?&st:0;\n  *(OrientationMatrix**)(actor+0x1d4)=mat;\n  obj[11]=256;D_800CC5E8[a[3]].object=next()?(u8*)obj:0;\n  take(D_800981A0[a[5]],16);\n  D_8009864C=val();D_80098650=val();D_80098654=val();D_80098658=val();D_8009865C=val();\n  take(mat,128);take(&st,48);\n  for(int j=48;j<58;j++)((u8*)&st)[j]=next();\n  for(int j=29;j<35;j++)((u16*)&st)[j]=next();\n  actor[0x2ca]=next();take(D_800C3FD0,12);D_800C3FDC=next();D_800C3FE0=val();D_800C3FE4=val();take(focus,12);\n  if(a[12]>3)__builtin_trap();\n  func_15038620(a[0],a[1],focus,a[3],a[4],a[5],a[6],a[7],a[8],a[9],a[10],a[11],a[12]);\n  verify(mat,32);verify(&st,12);\n  for(int j=48;j<58;j++)check(((u8*)&st)[j]);\n  for(int j=29;j<35;j++)check(((u16*)&st)[j]);\n  check(actor[0x2ca]);verify(D_800C3FD0,3);check(D_800C3FDC);check(word(D_800C3FE0));check(word(D_800C3FE4));verify(focus,3);\n }\n check(0xabcdef01);\n __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");__builtin_unreachable();\n}'
    )
    n = int(sys.argv[2])
    trace = [n]
    run, sites = vm(slot, trace)
    for i in range(n):
        run(i)
    trace.append(0xABCDEF01)
    with tempfile.TemporaryDirectory(dir="/tmp") as folder:
        p = Path(folder)
        (p / "candidate.h").write_text(header)
        (p / "fixture.c").write_text(fixture)
        (p / "cases.bin").write_bytes(struct.pack("<%dI" % len(trace), *trace))
        for opt in ["-O0", "-O2"]:
            cmd = [
                str(root / v) if v.startswith("conker/") else v
                for v in native_command(opt)
            ]
            # Axis is limited to 0..3 by both callers. Each nonzero blend path initializes weight.
            cmd += [
                "-I.",
                "-fno-strict-aliasing",
                "-Wno-error=maybe-uninitialized",
                "-Wno-unused-variable",
                "-Wno-unused-function",
                "-fno-builtin",
                "-fno-math-errno",
                "fixture.c",
                "-o",
                "native",
            ]
            sp.run(cmd, cwd=p, check=True)
            sp.run([p / "native"], cwd=p, check=True)
            print(opt, n, len(trace) * 4, len(sites))


if __name__ == "__main__":
    main()
