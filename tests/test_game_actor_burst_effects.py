"""Actor burst effects from 1344 retail guest cases."""
import hashlib
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import struct
import tempfile
import unittest


@unittest.skipUnless(sys.platform.startswith("linux") and platform.machine() in ("x86_64", "i686")
                     and shutil.which("gcc"), "requires Linux x86 GCC and 32-bit execution")
class ActorBurstEffects(unittest.TestCase):
    def test_actor_burst_effects(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_161520.c").read_text()
        rom_path = root / "conker/conker.us.bin"
        if not rom_path.exists():
            self.skipTest("requires local retail image for effect tables")
        rom = rom_path.read_bytes()
        body = text[text.index("extern s32 *D_80089A20"):text.index("#undef BURST_DESCRIPTOR")]
        # The ground record and query prototype are shared with earlier callbacks.
        end = text.index("} Ground161520;") + len("} Ground161520;")
        ground = text[text.rindex("typedef struct {", 0, end):end]
        query = next(line for line in text.splitlines() if line.startswith("void func_1504715C("))
        body = ground + "\n" + query + "\n" + body
        # Keep descriptor flags in guest byte order. Model the three interior
        # symbols as aliases in one array so pointer comparisons work on x86.
        def vals(a,n):
         return ','.join(hex(x) for x in struct.unpack_from('>'+str(n)+'I',rom,a-0x80000000+0x1a4ac0))
        prefix=r"""
        typedef unsigned int u32;typedef int s32;typedef unsigned char u8;typedef short s16;typedef unsigned short u16;typedef float f32;
        typedef struct {f32 x,y,z;} Position161520;
        #define NULL 0
        #define BITS(x) (*(u32 *)&(x))
        s32 func_15134070(u8 *);
        void func_1513A24C(Position161520 *,s32 *,f32 *,s32,f32,u8,u8,u8 *,void *,u8,s32);
        void func_1513A48C(Position161520 *,u8,s32);
        u32 func_150ADA20(void);
        u8 descriptors[320]={"""+','.join(map(str,rom[0x248a98:0x248bd8]))+"""};
        #define D_800A3FD8 descriptors[0]
        """
        body=body.replace(', D_800A3FF8, D_800A40C8, D_800A40F8','')
        prefix+='#define D_800A3FF8 descriptors[32]\n#define D_800A40C8 descriptors[240]\n#define D_800A40F8 descriptors[288]\n'
        suffix='\ns32 *D_80089A20[20]={'+vals(0x80089a20,20).replace('0x','(s32*)0x')+'};\ns32 D_800A3F14[20]={'+vals(0x800a3f14,20)+'},D_800A3F64[20]={'+vals(0x800a3f64,20)+'};\nf32 D_800A3C30[1], D_800A4630='+struct.unpack_from('>f',rom,0x2490f0)[0].hex()+'f;\n'
        suffix+=r"""
        u32 k,out[1344][48],*cursor;
        u8 actor[812] __attribute__((aligned(4)));
        Position161520 *pos;
        Ground161520 *g;
        #define emit(v) (*cursor++=(u32)(v))
        #define check(v) if(!(v))__builtin_trap()
        void func_1515C244(u8 *a,Position161520 *p,f32 *w,f32 *h){
         check(a==actor);emit(0x1515c244);pos=p;p->x=1;p->y=2;p->z=3;*w=*h=4;
        }
        s32 func_15134070(u8 *a){check(a==actor);emit(0x15134070);int i=k/32%21;return i==20?99:i;}
        void func_1504715C(Ground161520 *p,u8 *a){check(a==actor);emit(0x1504715c);g=p;for(int i=0;i<9;i++)((u32 *)p)[i]=i;}
        void func_1513A24C(Position161520 *p,s32 *s,f32 *t,s32 n,f32 scale,u8 type,u8 flag,u8 *a,void *ground,u8 ch,s32 ctx){
         check(p==pos && a==actor && g==ground && t==D_800A3C30);
         emit(0x1513a24c);emit(s);emit(0x800a3c30);emit(n);emit(BITS(scale));emit(type);emit(flag);emit(ch);emit(ctx);
        }
        void func_15150D1C(void *b,u8 ch,s32 ctx){
         Burst161520 *c=b;emit(0x15150d1c);
         for(int i=0;i<5;i++)emit(((u32*)c)[i]);
         for(int i=10;i<14;i++)emit(((u16*)c)[i]);
         for(int i=7;i<10;i++)emit(((u32*)c)[i]);
         emit(c->lifetime);emit(c->lifetimeRange);emit(c->special);emit(ch);emit(ctx);
        }
        u32 func_150ADA20(void){emit(0x150ada20);return k*2654435761u;}
        void func_151A9834(Position161520 *p,f32 a,f32 b,void *ground,s32 n,s32 x,u8 *s,u8 ch,s32 ctx){
         check(p==pos && g==ground);emit(0x151a9834);emit(BITS(a));emit(BITS(b));emit(n);emit(x);emit(*s);emit(ch);emit(ctx);
        }
        void func_151C61A0(Position161520 *p,void *ground,u8 ch,s32 ctx){check(p==pos && g==ground);emit(0x151c61a0);emit(ch);emit(ctx);}
        void func_1513A48C(Position161520 *p,u8 ch,s32 ctx){check(p==pos);emit(0x1513a48c);emit(ch);emit(ctx);}
        void _start(void){
         *(f32*)(actor+332)=2;*(f32*)(actor+336)=5;
         for(k=0;k<1344;k++){
         cursor=out[k];actor[4]=k>=672?22:1;
         func_15136C3C(k%127?actor:0,k&1,k>>1&1,k>>2&1,k>>3&1,k>>4&1,k&255,k+1);
         check(cursor<=out[k]+48);
         }
         __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(out),"d"(sizeof(out)):"memory");
         __asm__ volatile("int $0x80"::"a"(1),"b"(0));
        }
        """
        with tempfile.TemporaryDirectory() as tmp:
            exe = str(Path(tmp) / "effect")
            subprocess.run(["gcc", "-O2", "-m32", "-mstackrealign", "-msse2",
                            "-mfpmath=sse", "-ffp-contract=off", "-D_LANGUAGE_C",
                            "-D_FINALROM", "-DF3DEX_GBI_2", "-D_MIPS_SZLONG=32",
                            "-nostdinc", "-Iconker/include", "-Iconker/include/2.0L",
                            "-Iconker/include/2.0L/PR", "-Iconker/include/libc",
                            "-nostdlib", "-fno-builtin", "-fno-pie", "-no-pie",
                            "-fno-strict-aliasing", "-fno-stack-protector", "-x", "c", "-", "-o", exe],
                           input=(prefix + body + suffix).encode(), check=True, cwd=root)
            result = subprocess.check_output([exe])
            self.assertEqual(len(result), 258048)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "4c257d484fa4f7f83e6244e13afd6e593231b1ff60e61eeaaa325d03093544e1")
