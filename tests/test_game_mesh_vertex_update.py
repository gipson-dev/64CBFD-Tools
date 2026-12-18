"""Native vertex rotation and inherited callback homes for func_1511B7D4."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


@unittest.skipUnless(shutil.which('gcc'), 'requires native GCC')
class MeshVertexTests(unittest.TestCase):
    def test_rotation_and_skipped_initialization(self):
        text = (ROOT / 'conker/src/game/generated_142560.c').read_text()
        start = text.index('void func_1511B7D4(')
        end = text.index('#undef MESH_VERTICES', start) + len('#undef MESH_VERTICES')
        program = '''
#include <math.h>
#include <assert.h>
#include <stdint.h>
#include <string.h>
typedef uint8_t u8;
typedef int16_t s16;
typedef int32_t s32;
typedef uint32_t u32;
typedef float f32;
typedef struct { struct { s16 ob[3]; u8 padding[10]; } v; } Vtx;
u8 D_800A2F70=8, D_800A2F71[]={0,0,1,1,2,0,3,1,4,0,5,1,6,1,7,0};
u8 D_800BE9C0;
f32 D_800A31CC;
''' + text[start:end] + '''
static Vtx buffers[3][8];
static u8 *record, *parent[2];
static int reads, lookups;
u8 *meshStackPointer(s32 offset) {
    static const int offsets[]={-52,-4,-48};
    assert(reads<3 && offset==offsets[reads++]);
    return offset==-4?D_800A2F71:parent[offset==-48];
}
Vtx *meshVertexBuffer(u8 *base, s32 off) {
    assert(base==record && (off==40 || off==32+4*D_800BE9C0));
    lookups++;
    return buffers[(off-32)/4];
}
#define AT(type,base,offset) (*(type *)((base)+(offset)))
int main(void) {
    u32 bits=0x3c8efa35;
    memcpy(&D_800A31CC,&bits,4);
    for(int i=0;i<512;i++) {
        union { u32 aligned; u8 bytes[800]; } storage={0};
        record=storage.bytes+320;
        reads=lookups=0;
        int skip=i&1, dirty=(i>>1)&3, counter=(i>>3)%3;
        D_800BE9C0=(i>>5)&1;
        AT(s32,record,60)=skip;
        AT(s32,record,124)=counter;
        for(int j=0;j<2;j++) {
            parent[j]=skip?record+160*(j+1):record-160*(j+1);
            AT(f32,parent[j],8)=(i-177)*(j+1)*0.75f;
            AT(f32,record,128+4*j)=AT(f32,parent[j],8)+((dirty>>j)&1);
            AT(s16,parent[j],16)=j*11-33;
            AT(s16,parent[j],18)=j*37+7;
        }
        AT(s16,record,16)=32;
        AT(s16,record,18)=-44;
        AT(s16,record,20)=17;
        memset(buffers,0,sizeof buffers);
        for(int j=0;j<8;j++) {
            buffers[2][j].v.ob[0]=i+j;
            buffers[2][j].v.ob[1]=j-300;
            buffers[2][j].v.ob[2]=-i;
        }
        Vtx expected[3][8];
        memcpy(expected,buffers,sizeof buffers);
        int active=!skip && (dirty || counter);
        if(active) for(int j=0;j<8;j++) {
            u8 *p=parent[D_800A2F71[2*j+1]];
            int x=AT(s16,p,16), y=AT(s16,p,18);
            float a=-AT(f32,p,8)*D_800A31CC;
            float dx=i+j-x+32, dy=j-300-y-44;
            s16 *v=expected[D_800BE9C0][j].v.ob;
            v[0]=x+(int)(dx*cosf(a)+dy*sinf(a));
            v[1]=y+(int)(dy*cosf(a)-dx*sinf(a));
            v[2]=17-i;
        }
        func_1511B7D4(record);
        assert(!memcmp(buffers,expected,sizeof buffers));
        assert(reads==3*skip && lookups==48*active);
        assert(AT(s32,record,124)==(dirty?1:counter?counter-1:0));
        for(int j=0;j<2;j++) assert(AT(f32,record,128+4*j)==AT(f32,parent[j],8));
    }
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            c = Path(tmp) / 'mesh.c'
            exe = c.with_suffix('.exe')
            c.write_text(program)
            for level in ('0', '2', '3'):
                subprocess.run(['gcc', '-O' + level, '-std=c99', '-Wall', '-Werror',
                                '-ffp-contract=off', '-fno-strict-aliasing',
                                '-fsanitize=undefined', '-fsanitize-undefined-trap-on-error',
                                str(c), '-lm', '-o', str(exe)], check=True)
                subprocess.run([str(exe)], cwd=tmp, check=True)
