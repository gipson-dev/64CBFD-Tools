"""Check multi-frame title input and menu selection on a 32-bit host."""
from pathlib import Path
import subprocess
import tempfile
import sys

HARNESS = r"""
_Static_assert(__builtin_offsetof(TitleInputView, fade) == 8, "fade offset");
_Static_assert(__builtin_offsetof(TitleInputView, actions) == 32, "actions offset");
_Static_assert(__builtin_offsetof(TitleInputView, page) == 44, "page offset");
_Static_assert(__builtin_offsetof(TitleInputView, stickX) == 46, "stickX offset");
_Static_assert(__builtin_offsetof(TitleInputView, stickY) == 50, "stickY offset");
_Static_assert(__builtin_offsetof(TitleInputView, repeatX) == 54, "repeatX offset");
_Static_assert(__builtin_offsetof(TitleInputView, repeatY) == 58, "repeatY offset");
_Static_assert(__builtin_offsetof(TitleInputView, mode) == 62, "mode offset");
_Static_assert(__builtin_offsetof(TitleInputView, submenu) == 63, "submenu offset");
_Static_assert(__builtin_offsetof(TitleInputView, previousSubmenu) == 64, "previousSubmenu offset");
_Static_assert(__builtin_offsetof(TitleInputView, field41) == 65, "field41 offset");

static s8 menu[96] __attribute__((aligned(4)));
static s32 camera[12];
static u8 *messages[144];
static int selected, alpha, transitions;
s8 *D_8008FDD4=menu, D_8008FE30, D_800E0C00[16];
u8 D_8008FDA4, D_8008FD80, D_8008FD84, D_800E0B96, D_800C35EA;
u8 **D_800E0BD8=messages;
s32 D_800BE9E4=1, D_800E0A90;
s8 D_8008FDA8, D_8008FD70, D_8008FE44[16], D_8008FDDC, D_8008FE40, D_8008FEF8;
s8 D_8008FE2C, D_800E0A96;
u8 D_800E0A94, D_800E0A95, D_8008FE34, D_8008FDE4;
s16 D_8008FEFC;
s32 *D_800DBFF0=camera, D_800BE9F0, D_8008FE24;
f32 D_8008FE38, D_8008FE3C, D_8008FDE8;
OSContPad D_800BE918[4];
u16 D_800BE930[4];

void func_1501D348(s32 a,s32 b,s32 c,s32 d,s32 e){transitions++;}
void func_151E530C(void){}
void func_151EDF4C(void){}
void func_15007778(void){}
void func_151E7DC0(void){}
void func_151E81EC(void){}
void func_150076BC(s32 n){}
void func_15007684(void){}
void func_1500764C(void){}
void func_1504332C(u8 r,u8 g,u8 b,u8 a){alpha=a;}
void func_15042D94(s32 x,s32 y,u8 flags,u8 *s,...){}
void func_1000E7A0(u32 channel,s32 mode){}
void func_151DF1BC(void){selected=1;}
s32 func_151DF574(void){selected=2;return 0;}
void func_151DFF38(void){selected=3;}
void func_151E0424(void){selected=10;}
s32 func_151E1744(void){selected=11;return 0;}
void func_151E09DC(void){selected=12;}
void func_151E2284(void){selected=13;}
void func_151E0B70(void){selected=14;}
void func_151E1214(void){selected=15;}

static int check(void){
    u16 *action=(u16 *)(menu+32);
    f32 *fade=(f32 *)(menu+8);
    *fade=1.0f;
    menu[44]=1;
    for(int i=0;i<5;i++){
        func_151DE8F0();
        if(D_8008FDA4!=i+1 || selected!=(i==4))return 1;
    }
    D_800BE918[0].stick_x=50;
    D_800BE918[1].stick_y=-50;
    func_151DE8F0();
    if(action[0]!=8 || action[1]!=8 || action[2]!=2)return 2;
    for(int i=0;i<50;i++){
        func_151DE8F0();
        if(action[0] || action[2])return 3;
    }
    if(menu[54]!=40 || menu[59]!=40)return 4;
    func_151DE8F0();
    if(action[0]!=8 || action[2]!=2)return 5;
    D_8008FDDC=1;
    for(int i=0;i<20;i++){
        func_151DE8F0();
        if(action[0])return 6;
    }
    D_800BE918[0].stick_x=0;
    D_800BE930[0]=0x8000;
    *fade=0.75f;
    func_151DE8F0();
    if(action[0] || action[1]!=16 || D_800E0A94!=128 || D_8008FDDC)return 7;
    *fade=1.0f;
    D_8008FEFC=150;
    func_151DE8F0();
    if(action[0]!=16 || D_8008FEFC!=120 || alpha!=192)return 8;
    /* Compare every signed timer at a one-tick step with an independent
       piecewise opacity calculation. A negative sentinel detects no draw. */
    for(int button=0;button<3;button++){
        D_800BE930[0]=button==0 ? 0 : button==1 ? 0x8000 : 0x1000;
        for(int start=-32768;start<=32767;start++){
            int remaining=start>0 ? start-1 : start;
            int expected=remaining;
            int draw=-1;
            if(remaining>60){
                int level=remaining<=180 ? 8*(remaining-60) : 255-8*(remaining-180);
                if(level<0)level=0;
                if(level>255)level=255;
                draw=(3*level+3)/4;
                if(remaining<=180){
                    if(button)expected=120;
                    else if(remaining>120)expected=140;
                }
            }
            D_8008FEFC=start;
            alpha=-1;
            func_151DE8F0();
            if(D_8008FEFC!=expected)return 11;
            if(alpha!=draw)return 12;
        }
    }
    D_8008FEFC=0;
    D_800BE930[0]=0x1000;
    menu[62]=1;
    for(int i=0;i<6;i++){
        menu[63]=i;
        func_151DE8F0();
        if(selected!=10+i || menu[64]!=i || action[0]!=16)return 9;
    }
    D_8008FD80=1;
    func_151DE8F0();
    func_151DE8F0();
    if(transitions!=1 || D_8008FD80)return 10;
    return 0;
}
void _start(void){int r=check(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
"""


def check(source,conker):
    owner=source.read_text()
    start=owner.index('/* Title input callback for mode 3')
    end=owner.index('#undef TITLE_ACTIONS',start)+len('#undef TITLE_ACTIONS')
    body='#include <ultra64.h>\nvoid func_1500764C(void);\n'+owner[start:end]+'\n'
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'probe.c').write_text(body+HARNESS)
        for opt in ('-O0','-O2'):
            subprocess.run(['gcc','-m32','-mstackrealign','-mpreferred-stack-boundary=2','-msse2','-mfpmath=sse',opt,'-fno-strict-aliasing','-DF3DEX_GBI_2',
                '-D_LANGUAGE_C','-D_FINALROM','-Iinclude','-Iinclude/2.0L','-Iinclude/2.0L/PR',
                str(p/'probe.c'),'-nostdlib','-static','-ffreestanding','-fno-pie','-o',str(p/'probe')],cwd=conker,check=True)
            subprocess.run([str(p/'probe')],check=True)


if __name__=='__main__':
    tools=Path(__file__).resolve().parents[1]
    conker=tools.parent/'conker'
    check(Path(sys.argv[1]) if len(sys.argv)>1 else conker/'src/game/generated_20AE20.c',conker)
    print('Multi-frame title input and 196608 timer cases passed at -O0 and -O2')
