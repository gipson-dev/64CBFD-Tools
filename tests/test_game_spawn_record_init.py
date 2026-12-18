"""Actor allocation and initialization from 256 retail guest cases."""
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
class SpawnRecordInit(unittest.TestCase):
    def test_spawn(self):
        root = Path(__file__).resolve().parents[2]
        text = (root / "conker/src/game/generated_AEB40.c").read_text()
        start = text.index("s32 func_15082A44(u8 *record")
        body = text[start:text.index("\n}", start) + 2]
        # A freestanding i386 fixture preserves four-byte guest pointers without libc.
        prefix=r'''
typedef signed char s8;
typedef unsigned char u8;
typedef short s16;
typedef unsigned short u16;
typedef int s32;
typedef unsigned int u32;
typedef float f32;
typedef struct { u8 bytes[812]; } struct127;
#define NULL ((void*)0)
u8 D_800CC2D0[26*812], slots[10],*D_800D210C=slots+1;
s8 playerFlags[10],*D_8008FE44=playerFlags+1,D_8008FD8C=2,D_800D2130=2;
s16 D_800D2132=-255;
u8 D_800C67F0,D_800BE616,D_80038080,D_800D2040[10];
s32 D_800BE9F0;
u8 D_800A7230[16]={1,[8]=2};
#define D_800A7240 (D_800A7230+16)
u8 descriptor[48],attachment[448],extra[12],list[8]={0,1,2,3,4,5,6,7};
u8 out[4096],*target;
int k,n;
#define CHECK(test) do{if(!(test))__builtin_trap();}while(0)
#define WORD(a,i) (*(u32*)((a)+(i)))
#define HALF(a,i) (*(u16*)((a)+(i)))
#define REAL(a,i) (*(f32*)((a)+(i)))
void emit(u32 x){WORD(out,n)=x;n+=4;}
void copy(u8*p,int len){for(int i=0;i<len;i++)out[n++]=p[i];}
void clear(u8*p,int len){for(int i=0;i<len;i++)p[i]=0;}
void func_1505F188(struct127*a){CHECK((u8*)a==target);emit(0x1505f188);}
u8 *func_1505ED34(void){emit(0x1505ed34);return target;}
void func_15084488(u8*r,int id,int c){CHECK(r==descriptor&&id==target[319]&&c==k);emit(0x15084488);}
void *allocate_memory(int size,int type,int zero,int mode){
 CHECK(type==1&&!zero&&((size==448&&!mode)||(size==12&&mode==2)));
 emit(0x10003c40);return size==448?attachment:k&4?extra:0;
}
void bzero(void*p,u32 len){CHECK(p==attachment&&len==448);emit(0x100226f0);clear(p,len);}
void func_1506160C(struct127*a,int b,int c,int d,int e){CHECK((u8*)a==target&&b==4&&!c&&!d&&!e);emit(0x1506160c);}
s32 func_151E5F64(int slot){CHECK(slot==target[295]);emit(0x151e5f64);return k%6;}
void func_150839B8(u8*a,int id,u8*r){CHECK(a==target&&id==r[4]&&r==descriptor);emit(0x150839b8);}
void func_150837D4(int slot,int id,int f){CHECK(D_800CC2D0+812*slot==target&&id==descriptor[4]&&f==1);emit(0x150837d4);}
int func_150838EC(u8*a,int b,int c,float f){CHECK(a==target&&!b&&!c&&f==1);emit(0x150838ec);return 0;}
int func_1503DA9C(u8*a,int b,int c,int d){CHECK(a==target&&b==target[4]&&!c&&!d);emit(0x1503da9c);return 0;}
u8 *func_15083568(u8*a,int b,float f,int c){CHECK(a==target&&b==descriptor[41]&&f==1&&!c);emit(0x15083568);return 0;}
int func_150859AC(short slot,short field){CHECK((field==4&&slot==target[295])||(field==1&&target==D_800CC2D0+slot*812));emit(0x150859ac);return 7;}
#define ONE(fn,id) void fn(void*a){CHECK(a==target);emit(id);}
ONE(func_150829D8,0x150829d8)
ONE(func_150832AC,0x150832ac)
ONE(func_1514D15C,0x1514d15c)
ONE(func_15084C30,0x15084c30)
void func_15083384(struct127*a,int id){CHECK((u8*)a==target&&id==7);emit(0x15083384);}
int func_15084CB0(int id){CHECK(id==descriptor[4]);emit(0x15084cb0);return 12;}
int func_150849A0(u8*a){CHECK(a==target);emit(0x150849a0);return k%4;}
'''
        suffix=r'''
void _start(void){
 int indices[]={0,1,-1,6},ids[]={152,40,59,119,255,27};
 for(k=0;k<256;k++){
  int index=indices[k%4],force=k&8?3:0;
  int slot=force?2:index>=0&&index<2?index:k%17==0?25:7;
  target=D_800CC2D0+812*slot;
  clear(target,812);clear(attachment,448);clear(extra,12);clear(D_800D2040,10);
  u8 *r=descriptor;
  HALF(r,0)=k;r[3]=32;r[4]=ids[k%6];HALF(r,6)=42;HALF(r,8)=349;HALF(r,10)=-6;
  r[12]=k;r[13]=5;r[14]=k;r[15]=34;r[16]=k;r[17]=7;r[19]=k;HALF(r,20)=0xff50;
  WORD(r,24)=(k&1)<<21|(k&2)<<27|(k&4)<<21|(k&8)<<11;
  r[28]=5;r[29]=6;REAL(r,32)=1.25f;REAL(r,36)=2.25f;r[40]=6;r[41]=k&1;r[46]=k&16?255:0;
  D_800D210C[index]=k%23==0?1:k&128;D_8008FE44[index]=index==1?-2:0;
  D_800BE616=k&8;D_800BE9F0=k&32?29:0;D_80038080=k&64;D_800C67F0=0;
  WORD(target,796)=(u32)attachment;target[295]=255;target[713]=(k>>1)%7;WORD(target,708)=(u32)list;
  n=0;
  int answer=func_15082A44(r,index,101,k,force);
  emit(answer);emit(D_800D210C[index]);emit(D_800C67F0);
  CHECK(WORD(target,796)==(u32)attachment&&WORD(target,708)==(u32)list);
  WORD(target,796)=0x500000;WORD(target,708)=0x700000;
  if(WORD(target,324)){CHECK(WORD(target,324)==(u32)r);WORD(target,324)=0x300000;}
  if(WORD(target,608)){CHECK(WORD(target,608)==(u32)extra);WORD(target,608)=0x600000;}
  copy(target,812);copy(attachment,448);copy(extra,12);copy(D_800D2040,10);
  int sent=0;
  while(sent<n){
   int written;
   __asm__ volatile("int $0x80":"=a"(written):"a"(4),"b"(1),"c"(out+sent),"d"(n-sent):"memory");
   CHECK(written>0);sent+=written;
  }
 }
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");
 __builtin_unreachable();
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            exe = str(Path(tmp) / "release")
            subprocess.run(["gcc", "-O2", "-m32", "-nostdlib", "-fno-builtin", "-fno-pie", "-no-pie",
                            "-fno-strict-aliasing", "-fno-stack-protector", "-x", "c", "-", "-o", exe],
                           input=(prefix + body + suffix).encode(), check=True)
            result = subprocess.check_output([exe])
            self.assertEqual(len(result), 346312)
            self.assertEqual(hashlib.sha256(result).hexdigest(),
                             "70010efa502d596de774c33e9778e753d3934fdb30d32fe80615083ee46174cc")
