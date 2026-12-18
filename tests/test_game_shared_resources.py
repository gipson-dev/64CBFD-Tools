"""Shared resource release order and table contents from 512 retail guest cases."""
import hashlib
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import unittest


@unittest.skipUnless(sys.platform.startswith("linux") and platform.machine() in ("x86_64", "i686")
                     and shutil.which("gcc"), "requires Linux x86 GCC and 32-bit execution")
class SharedResources(unittest.TestCase):
    def test_release(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game/generated_AEB40.c").read_text()
        start = text.index("void func_15084558(struct127 *actor")
        body = text[start:text.index("\n}", start) + 2]
        # A freestanding i386 fixture preserves four-byte guest pointers without libc.
        prefix=r'''
typedef unsigned char u8;
typedef int s32;
typedef unsigned int u32;
typedef struct {s32 interaction_state;u8 id,unk5,p[702];u8 *ids;u8 q,unk2C9,t[98];} struct127;
_Static_assert(sizeof(struct127)==812,"actor stride");
struct127 actors[25];
#define D_800CC2D0 ((u8 *)actors)
u32 D_800D1588[187];
u8 *D_800D1C90[9],*D_800D19A0[9];
s32 D_800C5C08[6],D_800C6070[6];
void *D_800C6360[6];
u8 ids[]={0,1,2,3,4,6,7},list[3];
u32 output[8192],n;
void snapshot(u32 fn,u32 a,u32 b){
 output[n++]=fn;output[n++]=a;output[n++]=b;
 for(int i=0;i<187;i++)output[n++]=D_800D1588[i];
 for(int i=0;i<9;i++)output[n++]=(u32)D_800D1C90[i];
 output[n++]=D_800C5C08[5];output[n++]=D_800C6070[5];output[n++]=(u32)D_800C6360[5];
}
void func_1508434C(u8*p){snapshot(0x1508434c,0x800cc2d0+(p-D_800CC2D0),0);}
void func_100043B4(s32*p,u32 v){snapshot(0x100043b4,(u32)p,v);}
void func_10004074(void*p){snapshot(0x10004074,(u32)p,0);}
'''
        suffix=r'''
void _start(void){
 for(int k=0;k<512;k++){
  n=0;
  for(int j=0;j<25;j++){
   if(j>3&&j!=24)continue;
   actors[j].interaction_state=1;actors[j].id=j==0||(j==3&&k==0)?255:5;
   actors[j].unk5=j==1?2:1;actors[j].ids=j==3?ids:list;
   actors[j].unk2C9=j==3?k%7:j==2?0:k/4%4;
  }
  list[0]=k>=256?1:k%4;list[1]=k>=256?1:8;list[2]=k>=256?1:7;
  for(int j=0;j<9;j++){
   D_800D1588[j]=(k>=256&&j==1)||((k&1)&&j==2)?0:0x500010+256*(j==8?1:j);
   D_800D1C90[j]=(u8*)(((k&2)&&j==1)?0:0x600010+256*(j==8?2:j));
   D_800D19A0[j]=(u8*)((j==5&&k==1)||(j==0&&(k&4))?0:1);
  }
  for(int j=11;j<=14;j++)D_800D1588[j]=0x500010;
  D_800D1588[186]=0x500010;
  D_800C5C08[5]=k&32?0:0x700000;
  D_800C6070[5]=k&64?0:0x700100;
  D_800C6360[5]=(void*)(k&128?0:0x700200);
  func_15084558(&actors[3]);
  snapshot(0,0,0);
  u32 sent=0;
  while(sent<n*4){
   int r;
   __asm__ volatile("int $0x80":"=a"(r):"a"(4),"b"(1),"c"((u8*)output+sent),"d"(n*4-sent):"memory");
   if(r<=0)__builtin_trap();
   sent+=r;
  }
 }
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");
 __builtin_unreachable();
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            exe = str(Path(tmp) / "release")
            subprocess.run(["gcc", "-O2", "-m32", "-nostdlib", "-fno-pie", "-no-pie",
                            "-fno-strict-aliasing", "-fno-stack-protector", "-x", "c", "-", "-o", exe],
                           input=(prefix + body + suffix).encode(), check=True)
            result = subprocess.check_output([exe])
            self.assertEqual(len(result), 2991216)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "2b9fd27e781441c96929bff4bf821d37aad4689a1144a761436bf398bb687a7a")
