"""Exercise overlay transitions and verify the scheduler mapping for raw IDO."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
OverlayActor151814FC D_800CC2D0[4];
s32 D_80082FA0, D_800BE9E4=2;
u8 D_800DDD70[4], D_800DDD74[4], D_800BE9B4, D_800DDE20[4], D_800DDE3C[4];
u16 D_800DDD80[4];
f32 D_800DDDC8[4], D_800DDDD8[4], D_800DDDE8[4][2];
f32 D_800A7260[4]={0.8f}, D_800A7270[4]={0.965f};
static u8 effect[0x128];
static f32 matrices[13][4][4];
static s32 transformed;
f32 func_15048A40(u8 a){return 1;}
void func_150A7960(f32 m[4][4], f32 x,f32 y,f32 z,f32 *a,f32 *b,f32 *c){
    transformed = m==matrices[12] && y==80 && x==0 && z==0;
    *a=100; *b=-50; *c=0;
}
void func_1517F814(s32 mode,f32 x,f32 y,f32 z,s32 view){
    D_800DDDE8[view][0]=x;
    D_800DDDE8[view][1]=y;
}
f32 fabsf(f32 x){return x<0?-x:x;}
static int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
static int main(void){
    if(sizeof(OverlayActor151814FC)!=0x32C)return 1;
    D_800DDE20[0]=1;
    func_151814FC();
    if(D_800DDDC8[0]!=1)return 2;
    D_800CC2D0[0].effect=effect;
    effect[0x120]=3;
    func_151814FC();
    if(effect[0x120]!=4 || D_800DDD70[0]!=30 || D_800DDDC8[0]!=0.8f)return 3;
    D_800DDD70[0]=1;
    func_151814FC();
    if(D_800DDD70[0] || D_800DDD74[0]!=40 || effect[0x120]!=4)return 4;
    func_151814FC();
    if(effect[0x120]!=5)return 5;
    effect[0x120]=6;
    D_800DDDC8[0]=1;
    func_151814FC();
    if(effect[0x120]!=7 || *(u16 *)(effect+0x124)!=30 || D_800DDDD8[0])return 6;
    D_800DDE20[0]=0;
    D_800DDE3C[0]=1;
    D_800CC2D0[0].matrix=matrices;
    D_800CC2D0[0].type=1;
    D_800CC2D0[0].scale=2;
    D_800DDDC8[0]=0.8f;
    func_151814FC();
    if(!transformed || D_800DDDE8[0][0]!=85.75f || D_800DDDE8[0][1]!=-39.3125f)return 7;
    if(D_800DDE3C[0]!=2 || D_800DDD70[0]!=30)return 8;
    D_800DDD70[0]=0;
    func_151814FC();
    if(D_800DDE3C[0]!=3 || D_800DDD80[0]!=60)return 9;
    D_800DDD80[0]=2;
    func_151814FC();
    if(D_800DDE3C[0]!=4 || D_800DDDD8[0]!=-0.009f)return 10;
    D_800DDDC8[0]=0;
    func_151814FC();
    return D_800DDE3C[0] || D_800DDDC8[0]!=0;
}
"""

def check(source,conker):
    text = source.read_text()
    body = text.split("/* Non-matching placeholders")[0]
    body += "f32 func_15048A40(u8);\nvoid func_1517F814(s32,f32,f32,f32,s32);\n"
    body += text[text.index("extern u8 D_800DDD70"):text.index("#undef OVERLAY_EFFECT")]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'probe.c').write_text(body+HARNESS)
        for opt in ('-O0','-O2'):
            subprocess.run(['gcc','-m32','-msse2','-mfpmath=sse',opt,'-fno-strict-aliasing','-DF3DEX_GBI_2',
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
        subprocess.run(['./ido/cc', *flags, '-o', 'owner.o', 'owner.c'], cwd=p, check=True, capture_output=True)
        text, funcs, relocs = parse_object(p/'owner.o')
        fn = funcs['func_151814FC']
        pos = fn['value']
        assert fn['size'] == 1984
        body = bytearray(text[pos:pos+1984])
        subprocess.run(['mips-linux-gnu-objcopy','-j','.rodata','-O','binary','owner.o','constants.bin'],cwd=p,check=True)
        rom=(conker/'conker.us.bin').read_bytes()
        orig=rom[0x1ae9ac:0x1af178]
        assert (p/'constants.bin').read_bytes()[12:36]==rom[0x24bd54:0x24bd6c]
        addresses={'.rodata':0x800a7288}
        bindings = {}
        for off, entries in relocs.items():
            if not pos <= off < pos+1984:
                continue
            ((kind, name),) = entries
            val = addresses[name] if name in addresses else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            if name=='.rodata':
                bindings[off-pos]=kind
            struct.pack_into('>I', body, off-pos, value+delta)
        assert len(bindings)==12
        _, words=schedule(struct.unpack('>496I',body))
        assert struct.pack('>499I',*words)==orig
        dest.write_bytes(body)


def schedule(raw):
    # Map retail word positions to raw IDO positions. Preserve every raw
    # instruction once, duplicating only the two delay-slot fills.
    order = list(range(496))
    order[76:86] = [77,79,78,80,76,82,83,85,84,81]
    order[97:148] = [100,98,97]+list(range(101,142))+[143,142,474,144,99,146,147,145]
    order[173:179] = [173,172,174,177,175,176]
    order[191:197] = [191,192,193,195,194,190]
    order[230:235] = [230,229,232,233,231]
    order[253:261] = [253,252,260,254,257,255,258,256,259]
    order[404:406] = [403,402,None]
    assert len(order)==499
    assert sorted(i for i in order if i is not None)==sorted([*range(496),474,260])
    assert raw[474]==0x26520001 and raw[260]==0xc62e0000
    words=[]
    for j,i in enumerate(order):
        x=raw[i] if i is not None else 0
        if x>>26 in (1,4,5,6,7,20,21,22,23) or x>>21==0x228:
            dst=i+1+((x&65535)^32768)-32768
            target={474:477,260:262,100:100,254:256,144:144,229:230}.get(dst,order.index(dst))
            if i in (142,252):
                assert order[j+1]==dst
                target+=1
            x=(x&0xffff0000)|((target-j-1)&65535)
        words.append(x)
    return order,words


if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_1AC2F0.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native overlay cases and unguarded IDO owner passed')
