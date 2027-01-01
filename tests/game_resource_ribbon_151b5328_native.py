"""Compile the ribbon with the SDK headers and verify both vertex banks on a 32-bit host."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
RibbonView views[2], *D_800DBFF0 = views;
RibbonPoint D_800AA400, D_800AA40C;
u8 D_8008FB80, D_8008FB84, D_800BE9C0, D_80090F68[1];
u32 D_800D2C9C;
__typeof__(D_800A4AC8) D_800A4AC8;
f32 D_800AA41C=.1f, D_800AA420=.31415927f, D_800AA424=198.4f, D_800AA428=.1f;

void func_15143134(RibbonPoint *p, RibbonPoint *q, u8 *m) { *q=*p; }
f32 func_15143E64(RibbonPoint *p) { return sqrtf(p->x*p->x+p->y*p->y+p->z*p->z); }
Gfx *func_15142B7C(Gfx *g,u32 a,u32 b){return g+1;}
Gfx *func_15142E24(Gfx *g,void *a,s32 b,s32 c,s32 d,s32 e,s32 f,u8 h,void *i,u8 *j,s32 k){return g+1;}
Gfx *func_15142C10(Gfx *g,s32 a,s32 b,s32 c,s32 d,u8 *e){return g+1;}
Gfx *func_15142CF0(Gfx *g,s32 a,s32 b,s32 c,s32 d,s32 e,s32 f,u8 *h){return g+1;}
Gfx *func_1513F4E4(Gfx *g,u8 a,u8 *b){return g+1;}
Gfx *func_15142FBC(Gfx *g,u32 a,u32 b,u8 *c){return g+1;}

f32 sqrtf(f32 x){__asm__("fsqrt":"=t"(x):"0"(x));return x;}
f32 sinf(f32 x){__asm__("fsin":"=t"(x):"0"(x));return x;}
int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
static u64 owner[192], resources[2][80];
static Gfx out[40];
int main(void) {
    u8 *p=(u8 *)owner;
    ResourcePairPayload *pair=(ResourcePairPayload *)(p+40);
    int bank,view,i,j,mode;
    if(sizeof(RibbonView)!=0x9a0 || sizeof(Vtx)!=16 || sizeof(void *)!=4) return 1;
    for(bank=0;bank<2;bank++) for(view=0;view<2;view++) for(mode=0;mode<5;mode++){
        __builtin_memset(p,0xa5,sizeof(owner));
        D_800BE9C0=bank;
        for(i=0;i<2;i++){
            u8 *r=(u8 *)resources[i];
            pair->entries[i].resource=r;
            pair->entries[i].id=r[59]=23-i;
            *(s32 *)r=1;
            *(u8 **)(r+468)=r;
        }
        if(mode==1) pair->entries[0].id++;
        if(mode==2) *(s32 *)resources[1]=0;
        if(mode==3) *(u8 **)((u8 *)resources[1]+468)=0;
        pair->height=18;
        pair->zero=0;
        pair->extent=250;
        pair->inverseExtent=.004f;
        pair->factor=.7f;
        D_800AA40C.x=100;
        views[view].eye.y=mode==4?0:25;
        if(func_151B5328(out,p,view)!=out+((mode==0||mode==4)?36:0)) return 2;
        if((*(s16 *)(p+14)==-1)!=(mode==1||mode==2))return 3;
        for(i=0;i<88;i++){
            Vtx *v=(Vtx *)pair+i;
            int k=i-44*bank;
            if(k<0||k>=40||(mode>0&&mode<4)){
                for(j=0;j<16;j++)if(((u8 *)v)[j]!=0xa5)return 4;
            }else{
                if(v->v.ob[0]!=10*((k+2)/4) || v->v.ob[1])return 5;
                if(mode==4 && v->v.ob[2])return 6;
                if(mode==0 && k==0 && v->v.ob[2]!=-18)return 7;
                if(v->v.tc[0]!=((k%4==1||k%4==2)?1984:0))return 8;
                if(v->v.cn[0]!=255||v->v.cn[1]||v->v.cn[2]||v->v.cn[3]!=255)return 9;
            }
        }
    }
    return 0;
}
"""

def check(source, conker):
    text = source.read_text()
    body = text[:text.index('u8 *func_15083E90')] + text[text.index('typedef struct { f32 x, y, z; } RibbonPoint;'):text.index('/* Replace matching identity')]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'probe.c').write_text(body+HARNESS)
        for opt in ('-O0','-O2'):
            subprocess.run(['gcc','-m32',opt,'-fno-strict-aliasing','-DF3DEX_GBI_2',
                '-D_LANGUAGE_C','-D_FINALROM','-Iinclude','-Iinclude/2.0L','-Iinclude/2.0L/PR',
                str(p/'probe.c'),'-nostdlib','-static','-ffreestanding','-fno-pie','-o',str(p/'probe')],cwd=conker,check=True)
            subprocess.run([str(p/'probe')],check=True)

def compile_raw(source, conker, dest):
    """Resolve the raw IDO owner without applying retail word guards."""
    import sys
    import struct
    import shutil
    sys.path.insert(0, str(conker.parent))
    from tools.pad_generated_object import parse_object
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        shutil.copyfile(source, p/'owner.c')
        (p/'include').symlink_to(conker/'include')
        flags = ('-c -32 -G 0 -Xfullwarn -Xcpluscomm -signed -nostdinc -non_shared '
                 '-Wab,-r4300_mul -D_LANGUAGE_C -D_FINALROM -DF3DEX_GBI_2 -D_MIPS_SZLONG=32 '
                 '-woff 649,838 -I . -I include -I include/2.0L -I include/2.0L/PR '
                 '-I include/libc -O2 -g3 -mips2 -o32').split()
        (p/'ido').symlink_to(conker.parent/'ido/ido5.3_recomp')
        subprocess.run(['./ido/cc', *flags, '-o', 'owner.o', 'owner.c'], cwd=p, check=True)
        text, funcs, relocs = parse_object(p/'owner.o')
        fn = funcs['func_151B5328']
        pos = fn['value']
        assert fn['size'] == 1908
        body = bytearray(text[pos:pos+1908])
        for off, entries in relocs.items():
            if not pos <= off < pos+1908:
                continue
            ((kind, name),) = entries
            val = 0x15047D60 if name == 'sinf' else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            struct.pack_into('>I', body, off-pos, value+delta)
        orig = (conker/'conker.us.bin').read_bytes()[0x1e27d8:0x1e2f4c]
        assert sum(body[i:i+4] == orig[i:i+4] for i in range(0,1908,4)) == 309
        # Pin the nine recovered words in the eye-to-midpoint calculation.
        for i in (176, 178, 179, 182, 183, 184, 185, 186, 188):
            assert body[4*i:4*i+4] == orig[4*i:4*i+4]
        dest.write_bytes(body)

if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_1E26F0.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native ribbon cases and unguarded IDO owner passed')
