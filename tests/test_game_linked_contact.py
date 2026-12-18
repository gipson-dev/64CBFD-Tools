"""Compare linked-actor contact state and callback order with 1,024 retail MIPS cases."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


@unittest.skipUnless(sys.platform.startswith("linux") and sys.byteorder == "little" and shutil.which("gcc"),
                     "requires little-endian Linux GCC with low-address non-PIE data")
class LinkedContact(unittest.TestCase):
    def test_contact(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_77AD0.c").read_text()
        start = text.index("void func_15052F9C(struct127 *actor")
        body = text[start:text.index("\n}", start) + 2]
        # The original node lookup returns a 32-bit guest address.
        # Keep fixture data below 4 GiB and check it before the first call.
        code=r'''
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
typedef unsigned char u8; typedef unsigned short u16; typedef short s16; typedef int s32; typedef float f32;
typedef struct {u8 p[39],unk27,q[8],unk30,r[29],unk4E,rest[733];} Data;
typedef struct __attribute__((packed)){
 s32 interaction_state;u8 id,p[19];float y_position,x,y_velocity;u8 q[28];float unk40;
 u8 r[24];s32 unk5C;u8 s[5],unk65,t[16];u16 unk76,unk78,unk7A;
 u8 u[7],unk83,v[5],disable_run,w[119],unk101,h[34],unk124,immune,j[22],unk13C,l[19];
 float y_scale;u8 m[120];float unk1CC;u8 o[72];s32 unk218;u8 z[22],unk232,y[6],unk239,a[226];Data *unk31C;u8 tail[8];
} struct127;
_Static_assert(sizeof(struct127)==812,"stride");
struct127 D_800CC2D0[4],actor; Data data;
s32 D_800D1580,D_800BE9F0;u8 D_800C3E78=255,node[7];int kind,count;
#define B (&D_800CC2D0[3])
void logcall(int n){putchar(n);count++;}
s32 func_15033E84(u8*p){assert(p==(u8*)&actor);logcall(1);return kind>1?(s32)(uintptr_t)node:0;}
void func_1506E5FC(void){assert(D_800D1580==4);logcall(2);}
void func_1505E650(struct127*p,int v,float f,float g,float h,float j,int k){assert(p==B&&v==5&&f==1&&!g&&!h&&!j&&!k);logcall(3);}
void func_15083568(struct127*p,int v,float f,int g){assert(p==B&&v==121&&f==1&&!g);logcall(4);}
void func_1506160C(struct127*p,int v,int f,int g,int h){assert(p==B&&v==1&&!f&&!g&&!h);logcall(5);}
void func_15060F28(struct127*p,int v){assert(p==&actor&&!v);logcall(6);}
''' + body + r'''
int main(void){assert((uintptr_t)node<=UINT32_MAX);
for(kind=0;kind<4;kind++)for(int k=0;k<256;k++){
 memset(&actor,165,812);memset(B,165,812);memset(&data,165,812);count=0;
 actor.interaction_state=k&8?32:4;actor.id=kind?72:1;actor.unk124=3;actor.unk7A=k*7199;
 actor.y_position=50;actor.y_scale=1.5;B->y_position=(float[]){64,65,66,-2}[k>>6];B->y_velocity=k&16?0:-2;
 B->unk31C=&data;node[6]=kind==3?122:121;D_800BE9F0=k&32?6:2;D_800D1580=0;
 func_15052F9C(&actor,10,0x12345678,0x148,k&1,0x134,0x156,0x178,k&2,k&4);
 while(count++<8)putchar(0);
 assert(B->unk31C==&data);memset((u8*)B+796,165,8);
 fwrite(&actor,812,1,stdout);fwrite(B,812,1,stdout);fwrite(&data,812,1,stdout);putchar(D_800D1580);
}}
'''
        with tempfile.TemporaryDirectory() as tmp:
            exe = str(Path(tmp) / "contact")
            subprocess.run(["gcc", "-O2", "-no-pie", "-x", "c", "-", "-o", exe],
                           input=code.encode(), check=True, capture_output=True)
            result = subprocess.check_output([exe])
            self.assertEqual(len(result), 1024 * 2445)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "b466cc689d41c97804bd2411d32ec8cd60321c4ec02ad6f0e1601d385955ceb0")
