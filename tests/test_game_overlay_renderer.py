"""Exercise the packed overlay renderer with explicit guest cache-hit input."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(shutil.which('gcc'), 'requires native GCC')
class OverlayRendererTests(unittest.TestCase):
    def test_inherited_mode_and_packet(self):
        source = (ROOT / 'conker/src/game/generated_19A8B0.c').read_text()
        start = source.index('extern u8 *D_8008CA4C[];')
        end = source.index('\n}', source.index('Gfx *func_1516D738(', start)) + 2
        harness = '''
#include <assert.h>
#include <stdint.h>
typedef int16_t s16;
typedef uint8_t u8;
typedef int32_t s32;
typedef uint32_t u32;
typedef struct { struct { u32 w0, w1; } words; } Gfx;
#define gDPPipeSync(p) do { Gfx *q=(p); q->words.w0=0xE7000000; q->words.w1=0; } while(0)
#define gDPSetCombine(p,a,b) do { Gfx *q=(p); q->words.w0=0xFC000000|(a); q->words.w1=(b); } while(0)
#define gDPSetEnvColor(p,r,g,b,a) do { Gfx *q=(p); q->words.w0=0xFB000000; q->words.w1=((u32)(r)<<24)|((u32)(g)<<16)|((u32)(b)<<8)|(a); } while(0)
''' + source[start:end] + '''
u8 *D_8008CA4C[2], D_800D2DA8, D_800D2DA9, D_800D2DAA, D_800D2DAB;
s16 D_800DD1BC, D_800DD1C8, D_800DD1CA, D_800DD1CC;
u32 D_800D2C9C=0x200;
static u32 seed, bits;
static int reads, stage;
static u8 *packet;
u32 overlayRenderStackWord(s32 offset) {
    assert(offset==-60 && stage==1); reads++; return seed;
}
Gfx *func_15142E24(Gfx *p, void *texture, s32 packed, s32 width, s32 h, s32 v,
                   s32 index, u8 kind, u8 *dest, u8 *sync, s32 flags) {
    assert(stage++==0 && texture==D_8008CA4C[1] && packed==0xFE00 && width==2);
    assert(h==256 && v==256 && !index && kind==6 && !*sync && flags==3);
    packet=dest; return p;
}
Gfx *func_15142FBC(Gfx *p, u32 mode, u32 secondary, u8 *sync) {
    assert(stage++==1 && secondary==0x5049DC && !*sync);
    bits=mode; return p;
}
Gfx *func_15095760(Gfx *p, s16 *pos) {
    assert(stage++==2 && (u8 *)pos==packet);
    for(int i=0;i<5;i++) assert(pos[i]==-32000+i);
    assert(packet[10]==254 && !packet[13]); return p;
}
int main(void) {
    s16 data[20]={0}; u8 *rec=(u8 *)data, texture[16]={0};
    D_8008CA4C[1]=texture;
    for(int i=0;i<5;i++) data[7+i]=-32000+i;
    rec[26]=1; rec[27]=254; rec[28]=17; rec[29]=18; rec[30]=19; rec[31]=254;
    for(int i=0;i<512;i++) {
        int hit=i&1, mode=(i&2)?2:1, same=i&4;
        texture[10]=mode==2?5:0;
        D_800DD1BC=hit?mode:-1;
        rec[32]=i; rec[33]=255-i; rec[34]=i*7;
        D_800DD1C8=same?rec[32]:-1; D_800DD1CA=rec[33]; D_800DD1CC=rec[34];
        D_800D2DAB=255; stage=reads=0; seed=0x9010203U*i;
        Gfx commands[6]={0}, *q=commands;
        Gfx *end=func_1516D738(commands,rec,0);
        assert(stage==3 && reads==hit && bits==((hit?seed:mode==2?0x100000U:0U)|0x2E00));
        if(!hit || !same) assert((q++)->words.w0==0xE7000000);
        if(!hit) {
            assert(q->words.w0==(mode==2?0xFC30B5FFU:0xFC30B261U));
            assert((q++)->words.w1==(mode==2?0x5FFEFE38U:0x5566FF7FU));
        }
        if(!same) {
            assert(q->words.w0==0xFB000000U);
            assert((q++)->words.w1==(((u32)rec[32]<<24)|(rec[33]<<16)|(rec[34]<<8)));
        }
        assert(end==q && D_800DD1BC==mode && D_800DD1C8==rec[32]);
        assert(D_800D2DA8==17 && D_800D2DA9==18 && D_800D2DAA==19 && !D_800D2DAB);
    }
    return 0;
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            c = Path(tmp) / 'renderer.c'
            exe = c.with_suffix('.exe')
            c.write_text(harness)
            for level in ('0', '2', '3'):
                subprocess.run(['gcc', '-O' + level, '-std=c99', '-Wall', '-Werror',
                                '-fsanitize=undefined', '-fsanitize-undefined-trap-on-error',
                                str(c), '-o', str(exe)], check=True)
                subprocess.run([str(exe)], cwd=tmp, check=True)
