"""Check ring wraparound, edge orientation, fade and cursor movement in a 32-bit harness."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
struct108 views[2], *D_800DBFF0 = views;
u8 D_80090E78[1];
u32 D_800D2C9C, D_800A4AC8[4];
static Vtx vertices[32];
static int fail, calls;
void func_151D5D60(void *p,s16 view,s32 size,Vtx **v,u8 *flag) {
    if(size!=416 || flag) __builtin_trap();
    *v=fail?NULL:vertices;
    calls++;
}
#define COLOR(fn) void fn(s16 *a,s16 *b,s16 *c,s16 *d,u8 e,u8 f,u8 g,u8 h,u8 i,u8 j,u8 k,u8 l,u8 m,u8 n) { *a=e; *b=f; *c=g; *d=h; }
COLOR(func_151441A4)
COLOR(func_151442FC)
Gfx *func_15142B7C(Gfx *g,u32 a,u32 b){return g+1;}
Gfx *func_15142E24(Gfx *g,void *a,s32 b,s32 c,s32 d,s32 e,s32 f,u8 h,void *i,u8 *j,s32 k){return g+1;}
Gfx *func_15142C10(Gfx *g,s32 a,s32 b,s32 c,s32 d,u8 *e){return g+1;}
Gfx *func_15142CF0(Gfx *g,s32 a,s32 b,s32 c,s32 d,s32 e,s32 f,u8 *h){return g+1;}
Gfx *func_1513F4E4(Gfx *g,u8 a,u8 *b){return g+1;}
Gfx *func_15142FBC(Gfx *g,u32 a,u32 b,u8 *c){return g+1;}

f32 sqrtf(f32 x){__asm__("fsqrt":"=t"(x):"0"(x));return x;}
int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}

static RingMotionOwner owner;
static RingMotionPoint points[8];
static RingMotionParameters params;
static Gfx packets[40];
int main(void) {
    int view,head,count,i,k;
    if(sizeof(struct108)!=0x9a0 || sizeof(Vtx)!=16 || sizeof(RingMotionPoint)!=16 ||
       sizeof(RingMotionParameters)!=60 || (u8 *)&owner.parameters-(u8 *)&owner!=152)return 1;
    owner.capacity=8;
    owner.points=points;
    owner.parameters=&params;
    params.lifetimeLimit=192;
    params.decayValue=7;
    for(view=0;view<2;view++) for(head=0;head<8;head++) for(count=0;count<=7;count++) for(fail=0;fail<=1;fail++){
        int active=count>=2 && !fail;
        owner.head=head;
        owner.tail=(head-count+8)%8;
        owner.count=count;
        ((RingMotionXYZ *)((u8 *)&views[view]+0x2f8))->y=view?0:30;
        for(i=0;i<8;i++)points[(head+7-i)%8].position.x=100-10*i;
        __builtin_memset(vertices,0xa5,sizeof(vertices));
        calls=0;
        if(func_1515C6F4(&owner,packets,view)!=packets+(active?6+3*(count-1):0))return 2;
        if(calls!=(count>=2))return 3;
        for(i=0;i<32;i++){
            Vtx *v=&vertices[i];
            int j=i/2;
            if(!active || j>=count){
                for(k=0;k<16;k++)if(((u8 *)v)[k]!=0xa5)return 4;
                continue;
            }
            if(v->v.ob[0]!=100-10*j || v->v.ob[1] || v->v.ob[2]!=(view?0:(i%2?7:-7)))return 5;
            if(v->v.tc[0]!=j*(2048/(count-1)) || v->v.tc[1]!=(i%2?0:1023))return 6;
            if(v->v.cn[3]!=(192*j*(255/(count-1))>>8) || v->v.flag)return 7;
            if(v->v.cn[0]!=255 || v->v.cn[1]!=255 || v->v.cn[2]!=255)return 8;
        }
    }
    return 0;
}
"""


def check(source, conker):
    text = source.read_text()
    body = ('#include <ultra64.h>\ntypedef struct RingMotionOwner RingMotionOwner;\n'
            'typedef struct {u8 bytes[0x9a0];} struct108;\nextern struct108 *D_800DBFF0;\n'
            + text[text.index('typedef struct { f32 x, y, z; } RingMotionXYZ;'):text.index('extern s32 (*D_8008B080')]
            + text[text.index('extern u8 D_80090E78[];'):text.index('done:\n    return out;\n}')+len('done:\n    return out;\n}')])
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'probe.c').write_text(body+HARNESS)
        for opt in ('-O0','-O2'):
            subprocess.run(['gcc','-m32',opt,'-fno-strict-aliasing','-DF3DEX_GBI_2',
                '-D_LANGUAGE_C','-D_FINALROM','-Iinclude','-Iinclude/2.0L','-Iinclude/2.0L/PR',
                str(p/'probe.c'),'-nostdlib','-static','-ffreestanding','-fno-pie','-o',str(p/'probe')],cwd=conker,check=True)
            subprocess.run([str(p/'probe')],check=True)

def direct_words(code):
    """Verify the sample pointer swap and the earlier vertex mask rotations."""
    import hashlib
    import struct
    if hashlib.sha256(code).hexdigest() == '2acb907ba46d0b835b2269633d93945637274deb2175039b9930e92ca8bb4dfa':
        # Undo the f2/f12 exchange in the initial and repeated cross products.
        # Only the named COP1 operand fields may differ from the prior schedule.
        words = list(struct.unpack('>554I', code))
        for shift, sites in (
            (6, (228, 249, 276, 373, 386, 413)),
            (11, (247, 258, 277, 384, 395, 414)),
            (16, (254, 258, 277, 279, 281, 391, 395, 414, 416, 418)),
        ):
            for site in sites:
                assert words[site] >> 26 == 0x11
                assert (words[site] >> shift) & 31 in (2, 12)
                words[site] ^= (2 ^ 12) << shift
        restored = struct.pack('>554I', *words)
        assert hashlib.sha256(restored).hexdigest() == 'c355658cb70a964c55bc5d0a593560c3caf308b9fadb14c8913625f5fce6cca4'
        assert direct_words(restored) == 386
        return 392
    previous = 'd9c685fe58bf5abf83e5ee1098638752e1dbac9c6671b887088503b5e4d49df8'
    if hashlib.sha256(code).hexdigest() == previous:
        return 324
    if hashlib.sha256(code).hexdigest() == 'c355658cb70a964c55bc5d0a593560c3caf308b9fadb14c8913625f5fce6cca4':
        # Reverse only the t3/t4 swap for the two pointers. Word 205
        # still needs a guard for the data register used by the store.
        words = list(struct.unpack('>554I', code))
        for shift, reg, sites in (
            (11, 12, (54,)),
            (16, 12, (57, 76, 150, 171, 176)),
            (21, 12, (57, 210, 214, 229, 367, 369, 374)),
            (16, 11, (195,)),
            (21, 11, (203, 205, 207, 520, 521, 523, 527, 529, 531)),
        ):
            for i in sites:
                assert (words[i] >> shift) & 31 == reg
                words[i] ^= (11 ^ 12) << shift
        assert direct_words(struct.pack('>554I', *words)) == 365
        return 386
    assert hashlib.sha256(code).hexdigest() == 'c4f28cc449d8584af2e384dcf39ef50818971b675338d9b37df5ddaa3eaa89bd'
    words = list(struct.unpack('>554I', code))
    temps = (14, 15, 24, 25)
    for i in range(445, 534):
        # The first rotation ends after the third color store. The second
        # covers the alpha store through the loop backedge.
        word = words[i]
        op = word >> 26
        if op == 0:
            fields = (21, 16, 11)
        elif op == 0x11:  # MFC1 writes a GPR. Arithmetic uses FPRs only.
            fields = (16,) if (word >> 21) & 31 == 0 else ()
        elif op in (1, 0x31):
            fields = (21,)
        else:
            assert op in (9, 0x15, 0x20, 0x23, 0x24, 0x28, 0x29, 0x2b)
            fields = (21, 16)
        for shift in fields:
            reg = (word >> shift) & 31
            if reg in temps:
                original = temps[(temps.index(reg) - (1 if i < 455 else 2)) % 4]
                word = (word & ~(31 << shift)) | (original << shift)
        words[i] = word
    assert hashlib.sha256(struct.pack('>554I', *words)).hexdigest() == previous
    return 365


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
        subprocess.run(['./ido/cc', *flags, '-o', 'owner.o', 'owner.c'], cwd=p, check=True, capture_output=True)
        text, funcs, relocs = parse_object(p/'owner.o')
        fn = funcs['func_1515C6F4']
        pos = fn['value']
        assert fn['size'] == 2216
        body = bytearray(text[pos:pos+2216])
        expected = direct_words(body)
        for off, entries in relocs.items():
            if not pos <= off < pos+2216:
                continue
            ((kind, name),) = entries
            val = int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            struct.pack_into('>I', body, off-pos, value+delta)
        orig = (conker/'conker.us.bin').read_bytes()[0x189ba4:0x18a44c]
        assert sum(body[i:i+4] == orig[i:i+4] for i in range(0,2216,4)) == expected
        dest.write_bytes(body)

if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game_1897A0.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native ring cases and unguarded IDO owner passed')
