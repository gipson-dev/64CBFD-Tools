"""Actor cleanup callback order and slot flags from 1,536 retail guest cases."""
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
class ActorRelease(unittest.TestCase):
    def test_release(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game_83300.c").read_text()
        start = text.index("void func_15060F28(struct127 *actor")
        body = text[start:text.index("\n}", start) + 2]
        # A freestanding i386 fixture preserves four-byte guest pointers without libc.
        prefix=r'''
typedef unsigned char u8;
typedef int s32;
typedef unsigned int u32;
typedef struct { unsigned short unk0; u8 unk2; } struct129;
typedef struct { u8 pad[284]; void *unk11C; } struct126;
typedef struct { u32 id; } struct102;
typedef struct {
 u8 p[5],unk5,q[313],unk13F,r[4]; struct129 *unk144;
 u8 s[144];u32 pad1D8;u8 t[132],pad260[20],u[92];
 void *unk2D0;u8 pad2D4[4],v[41],unk301[23],w[4];struct126 *unk31C;
 u32 gap;u8 *channel_descriptor;u32 tail;
} struct127;
_Static_assert(sizeof(struct127)==812,"stride");
struct127 D_800CC2D0[4];
struct126 attachment,replacement;
struct129 record;
u8 D_800D210C[256];
s32 D_80082FA0;
#define A (&D_800CC2D0[3])
int k;
u32 output[300000],n;
u32 id(void*p){
 if(p==A)return 0x800cc2d0+812*3;
 if(p==&attachment)return 0x410000;
 if(p==&replacement)return 0x440000;
 return (u32)p;
}
void logevent(u32 addr,void*a,s32 b,s32 c){
 output[n++]=addr;output[n++]=id(a);output[n++]=b;output[n++]=c;
 output[n++]=record.unk2;output[n++]=D_800D210C[7];output[n++]=id(A->unk31C);
}
#define ONE(name,addr) void name(void*p){logevent(addr,p,0,0);}
ONE(func_1514D310,0x1514d310)
ONE(func_15084558,0x15084558)
ONE(func_10004074,0x10004074)
ONE(func_1516972C,0x1516972c)
ONE(func_10010AA8,0x10010aa8)
ONE(func_150303E4,0x150303e4)
ONE(func_15060D54,0x15060d54)
ONE(func_1505F188,0x1505f188)
void func_15188AD0(s32 a){logevent(0x15188ad0,(void*)a,0,0);if(k&64)A->unk31C=&replacement;}
void func_1503E260(s32 a){logevent(0x1503e260,(void*)a,0,0);}
void func_1504AF10(void*p,s32 b,s32 c){logevent(0x1504af10,p,b,c);}
void func_151695F0(void*p,s32 b){logevent(0x151695f0,p,b,0);}
void func_150626EC(void*p,s32 b){logevent(0x150626ec,p,b,0);}
void func_100043B4(void*p,s32 b){logevent(0x100043b4,p,b,0);}
'''
        suffix=r'''
void _start(void){
 int offsets[]={608,612,616,620,472,724,772,776,780,784,788,720,804};
 int reasons[]={0,1,2,5},flags[]={0,1,32,33},last[]={-1,0,1,3};
 for(int j=0;j<4;j++)for(int kind=1;kind<=3;kind++)for(k=0;k<128;k++){
  A->unk5=kind;A->unk13F=k&1?255:7;A->unk144=k&2?0:&record;
  record.unk0=flags[k>>2&3];record.unk2=0;D_800D210C[7]=219;
  D_80082FA0=last[k>>5];A->unk31C=k&16?&attachment:0;
  attachment.unk11C=(void*)(k&32?0x500000:0);
  for(int i=0;i<13;i++)*(u32*)((u8*)A+offsets[i])=k&(1<<(i%7))?0x600000+offsets[i]:0;
  func_15060F28(A,reasons[j]);
  logevent(0,0,0,0);
 }
 u32 sent=0;
 while(sent<n*4){
  int r;
  __asm__ volatile("int $0x80":"=a"(r):"a"(4),"b"(1),"c"((u8*)output+sent),"d"(n*4-sent):"memory");
  if(r<=0)__builtin_trap();
  sent+=r;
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
            self.assertEqual(len(result), 695296)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "b476e409e6b50dd4ce56f22105a8716d8be37e9b404f3fd0e538e79d9d7c9302")
