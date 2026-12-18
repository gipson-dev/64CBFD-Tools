"""Command text concatenation, parallel event runs and window submission."""
import itertools
import struct
from tools.tests.test_game_area_sampler_recovery import AreaOracle
from tools.tests.test_game_queued_segment_writer import STACK

ENTRY,LOAD,LENGTH,ALLOC,COPY,OPEN=0x15080828,0x1502B6BC,0x10022EEC,0x10003C40,0x10023A10,0x1516A7B0
BASE,FLAGS,LANG=0x800D1940,0x800D2E60,0x800BEAAB
MAIN,INTRO,TEXT,EVENTS,WINDOW=0x21000,0x22000,0x23000,0x24000,0x25000

class CommandOracle(AreaOracle):
    def record_call(self,target):
        self.calls.append(target)

    def execute(self,w):
        if w>>26==0 and w&63 in (4,36):
            a,b=self.r[w>>21&31],self.r[w>>16&31]
            self.r[w>>11&31]=(b<<(a&31))&0xffffffff if w&63==4 else a&b
        else:
            super().execute(w)

    def hook(self,target):
        a,b,c,d=self.r[4:8]
        sp=self.r[29]
        ret=0
        def block(p,n):return bytes(self.memory[p+i] for i in range(n))
        if target==LOAD:
            assert (a,b,c,d)==(0,0,0,3)
            second=len(self.calls)>1
            assert tuple(self.get(sp+i,4) for i in (16,20,24))==(26,7,67 if second else self.command)
            if second and self.failure==2:self.put(BASE+4,0,4)
            ret=INTRO if second else (0 if self.failure==1 else MAIN)
        elif target==LENGTH:
            assert a in (INTRO+32,MAIN+32)
            while self.memory[a+ret]:ret+=1
        elif target==ALLOC:
            assert (b,c,d)==(1,0,0)
            assert a==self.sizes.pop(0)
            ret=TEXT if self.sizes else EVENTS
        elif target==COPY:
            assert (a,b,c)==self.copies.pop(0)
            self.memory.update(enumerate(block(a,c),b))
        else:
            assert target==OPEN and (a,b,c,d)==(0,0,0,0x150807F4)
            assert self.get(sp+16,4)==BASE+24 and self.get(sp+20,4)==0
            assert block(BASE+24,60)==self.request
            ret=WINDOW
        for reg in (*range(1,16),24,25):self.r[reg]=0xBAD00000+reg
        self.r[2]=ret

def replay(words):
    seen=set()
    rows=list(itertools.product((0,1,2),(0,1),(0,1),(0,1),(0,15,66),(0,1,2)))
    rows.extend([(0,0,0,0,15,0,1),(0,0,0,0,15,0,2)])
    for j,row in enumerate(rows):
        special,skip,known,mute,cmd,kind=row[:6]
        fail=row[6] if len(row)>6 else 0
        prefix=not (special or skip)
        mem={p:0xcd for p in range(STACK-512,STACK+128)}
        def put(p,fmt,*v):mem.update(enumerate(struct.pack('>'+fmt,*v),p))
        for base,size in [(BASE,92),(TEXT,32),(EVENTS,1024),(WINDOW,32)]:
            mem.update(dict.fromkeys(range(base,base+size),0xa5))
        mem[BASE]=cmd
        mem[FLAGS+8]=16*skip
        mem[FLAGS+cmd//8]=mem.get(FLAGS+cmd//8,0)|(known<<(cmd%8))
        mem[FLAGS-32]=mute
        mem[LANG]=7
        strings=[b'hello\0',b'insert\0'] if kind else [b'\0',b'\0']
        runs=[b'\x12\x34\x56\x78',b'\x90\xab'] if kind!=2 else [b'\x12\x34'*254,b'\x90\xab'*3]
        for p,s,r in zip((MAIN,INTRO),strings,runs):
            put(p,'IIII',p+32,0,p+128,len(r)+1)
            mem.update(enumerate(s,p+32))
            mem.update(enumerate(r,p+128))
        vm=CommandOracle(words,mem.copy(),(special,0,0,0),entry=ENTRY,phase=j%2*8)
        vm.command,vm.failure=cmd,fail
        vm.sizes=[sum(map(len,strings))+1,sum(map(len,runs))]
        vm.copies=[(INTRO+32,TEXT,len(strings[1])),(MAIN+32,TEXT+len(strings[1]),len(strings[0])),
                   (INTRO+128,EVENTS,len(runs[1])),(MAIN+128,EVENTS+len(runs[1]),len(runs[0]))]
        calls=[LOAD]
        put(BASE+4,'I',0 if fail else MAIN)
        if fail!=1:
            mem[BASE+84]=0
            mem[BASE+85]=len(runs[0])//2
            put(BASE+88,'I',MAIN+128)
            put(BASE+8,'I',INTRO if prefix else 0)
            if prefix:calls.append(LOAD)
        if not fail:
            if prefix:
                calls.extend([LENGTH,LENGTH,ALLOC,COPY,COPY,ALLOC,COPY,COPY])
                put(BASE+12,'I',TEXT)
                mem.update(enumerate(strings[1][:-1]+b'\xbd'+strings[0],TEXT))
                mem.update(enumerate(runs[1]+runs[0],EVENTS))
                put(BASE+88,'I',EVENTS)
                mem[BASE+85]=(sum(map(len,runs))//2)&255
            mem[BASE+1]=1
            flags=0x38013
            if (prefix or special or not known) and not mute:flags|=0x60
            if special or cmd==66:flags|=0x80
            put(BASE+24,'IIB',flags,TEXT if prefix else MAIN+32,1)
            put(BASE+48,'IIIhhBBBB',BASE+72,BASE+76,BASE+80,0,100,255,255,255,0)
            put(BASE+72,'fff',78,48,9)
            vm.request=bytes(mem[BASE+i] for i in range(24,84))
            calls.append(OPEN)
            put(BASE+16,'I',WINDOW)
            mem[WINDOW+20]=0
        vm.run()
        assert vm.calls==calls,(row,vm.calls,calls)
        if prefix and not fail:assert not vm.copies and not vm.sizes
        assert {p:v for p,v in vm.memory.items() if not STACK-512<=p<STACK+128}=={p:v for p,v in mem.items() if not STACK-512<=p<STACK+128},row
        seen.update(vm.visits)
    return seen,len(rows)

from pathlib import Path
import subprocess
import tempfile
import unittest
from tools.tests.test_game_projected_packet_draw import native_command
ROOT = Path(__file__).resolve().parents[2]


class CommandTextTests(unittest.TestCase):
    def test_guest(self):
        rom=(ROOT/'conker/conker.us.bin').read_bytes()
        for offset in (0x96c34,0x96db4):
            self.assertEqual(struct.unpack_from('>I',rom,offset)[0],0x0c000000|(ENTRY>>2))
        seen,n=replay(struct.unpack_from('>240I',rom,0xadcd8))
        self.assertEqual(n,218)
        self.assertEqual(seen,set(range(ENTRY,ENTRY+960,4)))

    def test_native(self):
        src=(ROOT/'conker/src/game/generated_AD9B0.c').read_text()
        body=src[src.index('extern u8 D_800D2E40;'):src.index('\n}',src.index('void func_15080828('))+2]
        header=r'''
typedef int s32;
typedef unsigned int u32;
typedef unsigned char u8;
typedef short s16;
typedef unsigned short u16;
typedef float f32;
#define NULL ((void *)0)
u8 D_800D2E40,D_800D2E68,D_800D2E60[9],D_800D1940,D_800D1941,D_800BEAAB=7;
u8 D_800D1994,D_800D1995;
s32 D_800D1944,D_800D1948,D_800D194C,D_800D1950,D_800D1998,D_800D1958[12];
float D_800D1988,D_800D198C,D_800D1990;
void func_150807F4(u8 a,u8 b,s32 c){}
void bcopy(const void *a,void *b,s32 n){
    for(int i=0;i<n;i++)((u8 *)b)[i]=((const u8 *)a)[i];
}
'''
        harness=r'''
u16 first[]={11,22},second[]={33,44,55},events[6];
char joined[12];
u8 window[32];
CommandText15080828 mainText={"abc",0,second,7},intro={"hello",0,first,5};
int error,loads,allocs,opened,fail,prefix,mode,seen,mute;
void *func_1502B6BC(s32 *a,s32 b,s32 *c,s32 d,...){
    __builtin_va_list args;
    __builtin_va_start(args,d);
    if(a||b||c||d!=3||__builtin_va_arg(args,int)!=26||__builtin_va_arg(args,int)!=7||
       __builtin_va_arg(args,int)!=(loads?67:D_800D1940))error=1;
    __builtin_va_end(args);
    loads++;
    if(fail==1)return NULL;
    if(fail==2&&loads==2)D_800D1944=0;
    return loads==1?&mainText:&intro;
}
u32 strlen(const char *p){u32 n=0;while(p[n])n++;return n;}
int allocate_memory(int size,int b,int c,int d){
    if(size!=(allocs?10:11)||b!=1||c||d)error=1;
    return allocs++?(int)events:(int)joined;
}
u8 *func_1516A7B0(u32 id,s32 p,s32 m,u32 value,void *direct,s32 owner){
    TextRequest15080828 *r=direct;
    u32 flags=0x38013;
    if((prefix||mode||!seen)&&!mute)flags|=0x60;
    if(mode||D_800D1940==66)flags|=0x80;
    if(id||p||m||owner||value!=(u32)func_150807F4||direct!=D_800D1958||r->flags!=flags||
       r->count!=1||r->duration!=100||r->start||r->alpha||r->red!=255||r->green!=255||
       r->blue!=255||r->x!=&D_800D1988||r->y!=&D_800D198C||r->z!=&D_800D1990||
       *r->x!=78||*r->y!=48||*r->z!=9||r->text!=(prefix?joined:mainText.text))error=1;
    opened++;
    return window;
}
int run(void){
    for(int i=0;i<32;i++){
        mode=i&1;seen=(i>>1)&1;mute=(i>>2)&1;
        D_800D1940=(i&8)?66:15;
        prefix=!mode&&!(i&16);
        D_800D2E68=(i&16)?16:0;
        D_800D2E60[D_800D1940>>3]=seen<<(D_800D1940&7);
        D_800D2E60[8]|=D_800D2E68;
        D_800D2E40=mute;
        for(fail=0;fail<=(prefix?2:1);fail++){
            loads=allocs=opened=D_800D1941=0;window[20]=77;D_800D1994=90;
            joined[10]=99;events[5]=99;
            func_15080828(mode);
            if(error||loads!=1+(prefix&&fail!=1)||opened!=!fail||D_800D1941!=!fail||
               allocs!=(prefix&&!fail?2:0)||window[20]!=(fail?77:0))return 42;
            if(fail)continue;
            if(D_800D1950!=(int)window||D_800D1994||D_800D1995!=(prefix?5:3)||
               D_800D1998!=(prefix?(int)events:(int)second)||D_800D1948!=(prefix?(int)&intro:0))return 42;
            if(prefix){
                for(int k=0;k<10;k++)if(joined[k]!="hello\xbd" "abc"[k])return 42;
                for(int k=0;k<5;k++)if(events[k]!=11*(k+1))return 42;
                if(joined[10]!=99||events[5]!=99)return 42;
            }
        }
    }
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){
    __asm__ volatile("int $0x80" : : "a"(1), "b"(run()) : "memory");
}
'''
        with tempfile.TemporaryDirectory() as td:
            exe=Path(td)/'command'
            def run(code,opt):
                # The unused pad preserves IDO's stack layout.
                subprocess.run(native_command(opt)+['-Wno-unused-variable','-fno-strict-aliasing','-x','c','-','-o',exe],
                               input=header+code+harness,text=True,cwd=ROOT,check=True)
                return subprocess.run([exe],timeout=10).returncode
            for opt in ('-O0','-O2','-O3'):
                self.assertEqual(run(body,opt),0)
            for old,new in [('0xBD','0xBC'),('introLength + textLength + 1','introLength + textLength'),
                            ('0x60','0x20'),('duration = 100','duration = 99')]:
                self.assertIn(old,body)
                self.assertEqual(run(body.replace(old,new),'-O2'),42)
