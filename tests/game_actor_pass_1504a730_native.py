"""Compare actor flags, positions, timers and player masks on 32-bit hosts."""
from pathlib import Path
import struct
import subprocess
import tempfile

from tools.tests.test_game_projected_packet_draw import native_command


HEAD = r"""
#include <ultra64.h>
#include "functions.h"
#include "variables.h"
u16 D_800CBDA0[26];
u32 masks[4], *D_800DBF94 = masks;
struct131 records[4], *D_800DBEF4 = records;
struct104 mode, *D_800B0DF0 = &mode;
struct127 D_800CC2D0[26], *D_800D154C;
struct126 players[26];
struct108 cameras[26];
s8 D_8008FD8C;
u8 D_800BE9A0, D_800BE616, D_800BE9EC, D_800C3E78, D_800CC27C, D_800CC2B8, D_800D18A8;
s16 D_800CC264, D_800CC2BA;
u16 D_8008FDBC;
f32 D_800991A8=-1, D_800991AC=10, D_800991B0=4, D_800BE9A4, D_800BE9A8, D_800D1550[1];
s32 D_800BE9F0, D_800BE728[1], D_800BE9E4, D_800CC250, D_800CC280, D_800CC284;
s32 D_800CC2BC, D_800D1548, D_800D35DC;
static s32 trial, pads[4];
static void idle(s32 p) {}
static void update(s32 p) {
    struct127 *a = (struct127 *)p;
    if (!(trial % 7)) a->interaction_state = 0;
    else if (trial % 4) *(f32 *)(p+0x10+4*(trial%4)) = -17.25f;
}
void (*D_80086004[])(s32) = {0,idle};
void (*D_8008600C[])(s32) = {0,idle};
void (*D_80086014[])(s32) = {0,update};
"""

TAIL = r"""
void bzero(void *p, int n) { while(n--) ((u8 *)p)[n]=0; }
s32 func_1508295C(s32 x, u8 *p, s32 z) { return 0; }
void func_15060F28(struct127 *p, s32 x) {}
void func_1507D4F8(s32 x) {}
s32 func_1504C8BC(struct127 *p) { return trial/3%3; }
void func_150A11C4(struct127 *p) {}
void func_150A278C(struct127 *p) {}
void func_1507E73C(struct127 *p) {}
void func_1504AF10(struct127 *p, s32 x, s32 y) {
    D_800CC2BA = (u16[]){0,5,0x8003}[trial%3];
}
void func_15085710(s16 x, s16 y, s32 z) {}
s32 func_15061B4C(void) {return 0;}
void func_15080C64(void) {}
static u32 data[256*128], n;
static void emit(u32 x) {data[n++]=x;}
static void emitf(f32 x) {union {f32 f; u32 u;} v={x}; emit(v.u);}
void _start(void) {
    int slots[]={0,1,4,5,13,24};
    for (trial=0; trial<256; trial++) {
        bzero(D_800CC2D0,sizeof(D_800CC2D0));
        bzero(players,sizeof(players));
        bzero(records,sizeof(records));
        bzero(masks,sizeof(masks));
        D_800BE728[0]=(s32)pads;
        D_800BE9A0=2; D_800BE616=trial&1;
        D_8008FD8C=(s8[]){0,1,6,-1}[trial/2%4];
        D_800BE9E4=3; D_800D18A8=trial>>4&1;
        mode.unk49=trial>>3&1; mode.unk4A=trial>>5&1;
        D_800BE9A4=(f32[]){0.5f,3,7}[trial%3];
        D_8008FDBC=trial<<2; D_800CC2B8=6;
        D_800D1548=13; D_800CC250=55; D_800CC2BC=13;
        D_800D1550[0]=D_800BE9A8=0;
        D_800CC264=D_800CC280=D_800CC27C=0;
        for(int j=0;j<6 && trial;j++) {
            int i=slots[j], k=trial+i;
            struct127 *a=&D_800CC2D0[i];
            a->interaction_state=1; a->unkF4=-1; a->unkF8=0x400000;
            a->unk184=(u32)(k&7)<<28; a->unk25C=(k&2)<<8;
            a->unk31C=&players[i]; a->camera=k%3 ? &cameras[i] : 0;
            a->x_position=5; a->y_position=k%5 ? 3 : -2; a->z_position=2; a->unk48=1.25f;
            cameras[i].unk384=k&1 ? -1 : 2.75f; cameras[i].unk37C=3.25f;
            *(u16 *)&a->unk12=65535; *(s16 *)&a->unk38=-2;
            a->unk127=k&1 ? 255 : 2; a->unk137=k&1;
            ((u8 *)a)[0x1CA]=12; a->unk274=9; a->unk2FA=k%11!=0; a->unk300=9;
            players[i].unk195=k%9; players[i].pad56=k%4; players[i].unk57=1;
            D_800CBDA0[i]=k%4;
        }
        func_1504A730();
        emit(D_800D1548); emit(D_800CC250); emit(D_800CC2BC); emit(D_800CC2B8);
        emit(D_800CC27C); emit((u16)D_800CC264); emit(D_800CC280);
        emitf(D_800D1550[0]); emit(D_800BE9E4); emitf(D_800BE9A4); emitf(D_800BE9A8);
        for(int j=0;j<6;j++) {
            int i=slots[j]; struct127 *a=&D_800CC2D0[i];
            emit(a->interaction_state); emit(*(u16 *)&a->unk12); emit(a->unkF4);
            emitf(a->x_position); emitf(a->y_position); emitf(a->z_position);
            emitf(a->old_x_position); emitf(a->old_y_position); emitf(a->old_z_position);
            emit(a->unk274); emit(a->unk2FF); emit(a->unk300);
            emit(players[i].unk195); emit(players[i].pad56); emit(players[i].unk57);
        }
        for(int i=0;i<4;i++) {emit(masks[i]); emit(((u8 *)records)[i*160+79]);}
    }
    int written;
    asm volatile("int $0x80":"=a"(written):"a"(4),"b"(1),"c"(data),"d"(4*n):"memory");
    asm volatile("int $0x80"::"a"(1),"b"((u32)written!=4*n));
    __builtin_unreachable();
}
"""


def expected(globals_, local):
    def read(off, size=4):
        buf = local if off >= 0x100000 else globals_
        pos = off - (0x100000 if off >= 0x100000 else 0x80000)
        return int.from_bytes(buf[pos:pos+size], 'big')

    values = [read(0xD1548), read(0xCC250), read(0xCC2BC), read(0xCC2B8, 1),
              read(0xCC27C, 1), read(0xCC264, 2), read(0xCC280), read(0xD1550),
              read(0xBE9E4), read(0xBE9A4), read(0xBE9A8)]
    for i in (0, 1, 4, 5, 13, 24):
        a, p = 0xCC2D0 + 812*i, 0x101000 + 512*i
        values.extend([read(a), read(a+18, 2), read(a+244)])
        values.extend(read(a+x) for x in (20, 24, 28, 44, 48, 52))
        values.extend(read(a+x, 1) for x in (0x274, 0x2FF, 0x300))
        values.extend(read(p+x, 1) for x in (0x195, 0x56, 0x57))
    for i in range(4):
        values.extend([read(0x100600+4*i), read(0x100200+160*i+79, 1)])
    return struct.pack('<109I', *values)


def native(body, opt):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'actor.c'
        exe = path.with_suffix('')
        path.write_text(HEAD + body + TAIL)
        command = native_command(opt, False) + ['-fno-strict-aliasing', '-fwrapv', '-mstackrealign',
                                               str(path), '-o', str(exe)]
        result = subprocess.run(command, capture_output=True, cwd=Path(__file__).resolve().parents[2])
        if result.returncode:
            raise RuntimeError(result.stderr.decode()[-1500:])
        return subprocess.check_output([str(exe)])
