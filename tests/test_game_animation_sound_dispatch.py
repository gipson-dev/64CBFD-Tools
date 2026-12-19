"""Animation sound dispatch from 4096 retail guest cases."""
import hashlib
from pathlib import Path
import platform
import random
import struct
import shutil
import subprocess
import sys
import tempfile
import unittest


@unittest.skipUnless(sys.platform.startswith("linux") and platform.machine() in ("x86_64", "i686")
                     and shutil.which("gcc"), "requires Linux x86 GCC and 32-bit execution")
class AnimationSoundDispatch(unittest.TestCase):
    def test_animation_sound_dispatch(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_981E0.c").read_text()
        start = text.index("extern u8 *D_80086CAC[];")
        end = text.index("#undef SOUND_COMMAND", start) + len("#undef SOUND_COMMAND")
        body = text[start:end]

        def bits(x):
            return struct.unpack("<I", struct.pack("<f", x))[0]

        # Reproduce the packed commands and callback fixtures behind the retail digest.
        stream = bytearray()
        for k in range(4096):
            pick = random.Random(k).choice
            surface = pick([0, 3, 8, 12, 12])
            volume = pick([32767, 16383, 32000])
            sound = pick([0, 1, 128, 255])
            actor_id = k % 5
            target = pick([actor_id, 177, 0, 255])
            command = ((target << 24) | (int(k % 11 == 0) << 16) | ((k // 8 % 4) << 14)
                       | ((k % 8) << 11) | actor_id)
            if k == 4094:
                command = 0x7fffffff
            if k == 4095:
                command = 0xffffffff
            values = [
                command, actor_id, surface, volume, sound, pick([actor_id, 77]),
                k // 32 % 2, pick([0, 1, 2]), pick([-17, -18, 1]) & 65535,
                bits(pick([-10000, 2, 100])), 0x400000 if k % 3 else 0,
                bits(pick([-1, 0, 3, 31])), bits(pick([-3, 2, 10, 25, 31])),
            ]
            stream.extend(struct.pack("<13I", *values))

        prefix = r"""
#include <ultra64.h>
#include "functions.h"
#include "variables.h"
static u32 results[4096][16],*cursor,*row;
static struct127 actor;
static struct124 resource;
static struct126 attachment;
static u8 indirect=177;
struct124 *D_800D1C90[187];
struct127 *D_800D154C=&actor;
u8 *D_80086CAC[256];
s32 D_800D1580,D_80082FA0;
u32 D_800D187C;
f32 D_80099C48=-10000.0f;
static void emit(u32 x){*cursor++=x;}
u32 func_1510F8CC(u32 x){emit(0x1510f8cc);emit(x);return row[2];}
s32 func_1000F568(s32 x,u32 y){emit(0x1000f568);emit(x);emit(y);return 157;}
u16 func_10011EB8(s32 surface,s16 *volume,s32 sound){
    emit(0x10011eb8);emit(surface);emit(volume!=0);emit(sound);
    if(volume)*volume=row[3];
    return row[4];
}
s32 func_1001147C(u16 id){emit(0x1001147c);emit(id);return row[5];}
static void play(u32 fn,u16 id,void *a,s32 volume,s16 near,u16 far){
    if(a!=&actor)__builtin_trap();
    emit(fn);emit(id);emit(0x300000);emit(volume);emit(near);emit(far);
}
s32 func_10010154(u16 id,void *a,u16 v,s16 n,u16 f){play(0x10010154,id,a,v,n,f);return 0;}
s32 func_10010344(u16 id,void *a,s32 v,s16 n,u16 f){play(0x10010344,id,a,v,n,f);return 0;}
void func_10010630(u16 id,struct127 *a,s32 v,s16 n,u16 f){play(0x10010630,id,a,v,n,f);}
"""
        suffix = r"""
extern u32 inputs[][13];
__asm__(".pushsection .rodata\ninputs:\n.incbin \"inputs.bin\"\n.popsection\n");
void _start(void){
    unsigned k;
    D_80086CAC[130]=&indirect;
    resource.unk5=(s8)130;
    actor.unk184=23;
    actor.unk8E=65000;
    actor.y_position=10;
    for(k=0;k<4096;k++){
        row=inputs[k];
        cursor=results[k]+1;
        D_800D1580=row[0];
        D_800D187C=99;
        actor.id=row[1];
        D_800D1C90[actor.id]=&resource;
        resource.unk4=row[6];
        D_80082FA0=row[7];
        actor.unkCC=row[8];
        actor.unk118=*(f32*)&row[9];
        actor.unk31C=row[10]?&attachment:0;
        actor.y_velocity=*(f32*)&row[11];
        *(u32*)&attachment=row[12];
        func_1506BF5C();
        results[k][0]=D_800D187C;
        if(cursor>results[k]+16)__builtin_trap();
    }
    __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(results),"d"(sizeof(results)):"memory");
    __asm__ volatile("int $0x80"::"a"(1),"b"(0));
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "inputs.bin").write_bytes(stream)
            exe = str(Path(tmp) / "sound")
            subprocess.run(["gcc", "-Wa,-I" + tmp, "-O2", "-m32", "-mstackrealign", "-msse2",
                            "-mfpmath=sse", "-ffp-contract=off", "-D_LANGUAGE_C",
                            "-D_FINALROM", "-DF3DEX_GBI_2", "-D_MIPS_SZLONG=32",
                            "-nostdinc", "-Iconker/include", "-Iconker/include/2.0L",
                            "-Iconker/include/2.0L/PR", "-Iconker/include/libc",
                            "-nostdlib", "-fno-builtin", "-fno-pie", "-no-pie",
                            "-fno-strict-aliasing", "-fno-stack-protector", "-x", "c", "-", "-o", exe],
                           input=(prefix + body + suffix).encode(), check=True, cwd=root)
            result = subprocess.check_output([exe])
            self.assertEqual(len(result), 262144)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "34f03d91c92a6060dfd82b3c985615d29f54a24655a4582617f2d2bac4149687")
