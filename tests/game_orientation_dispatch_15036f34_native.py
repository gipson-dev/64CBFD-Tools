"""Check orientation dispatch and audit the raw switch table and branch layout."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
u8 D_800BE616;
static int queries, applied, pair, profile, mode, limit;
void func_1503B708(f32 *out,s32 a,s32 b,s32 player,f32 size,s32 range,
                  f32 *distance,s32 fixed,s32 invert,s32 flag,s32 variant) {
    queries++;
    limit=range;
    out[1]=200;
    if(*distance!=1600000000.0f) queries=-1;
}
s32 func_15038620(s32 a,s32 b,f32 *out,s32 player,s32 p,s32 m,s32 pass,
                  s32 count,s32 fixed,s32 special,s32 zero,s32 following,s32 variant) {
    applied++;
    pair=a*100+b;
    profile=p;
    mode=m;
    return 0;
}
static int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
static int main(void) {
    u8 *actor=D_800CC2D0+0x32c;
    D_800C3E78=1;
    func_15036F34();
    if(applied || queries || D_800C3FFA)return 1;
    actor[4]=123;
    func_15036F34();
    if(queries!=1 || applied!=1 || pair!=302 || D_800C3FFA!=1)return 2;
    *(u16 *)(actor+0x84)=7;
    func_15036F34();
    if(queries!=2 || pair!=2222 || profile!=10 || mode!=7 || D_800C3FE8[1]!=35)return 3;
    func_15036F34();
    if(queries!=2 || pair!=2626 || applied!=3)return 4;
    D_800C3FFA=1;
    *(u16 *)(actor+0x84)=20;
    func_15036F34();
    if(limit!=126 || profile!=11 || mode!=9 || D_800C3FE8[1]!=200)return 5;
    *(u16 *)(actor+0x84)=0;
    func_15036F34();
    if(queries!=3 || applied!=5 || D_800C3FE8[0]!=-99999 || D_800C3FE8[2]!=-99999)return 6;
    actor[4]=138;
    D_800BE616=1;
    func_15036F34();
    if(applied!=5)return 7;
    D_800BE616=0;
    D_800C3FFA=0;
    func_15036F34();
    if(applied!=6 || D_800C3FE8[1]!=100)return 8;
    actor[4]=18;
    D_800C3FFA=255;
    func_15036F34();
    return pair!=500 || D_800C3FFA!=0;
}
"""

def check(source,conker):
    text=source.read_text()
    body="""#include <ultra64.h>
u8 D_800C3E78, D_800C3FFA;
u8 D_800CC2D0[4*0x32c], D_80098068[16*24];
f32 D_800C3FE8[3];
s32 func_15038620();
"""
    body+=text[text.index('extern u8 D_800BE616;'):text.index('#undef ORIENTATION_ACTOR')]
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
        fn = funcs['func_15036F34']
        pos = fn['value']
        assert fn['size'] == 1888
        body = bytearray(text[pos:pos+1888])
        subprocess.run(['mips-linux-gnu-objcopy','-j','.rodata','-O','binary','owner.o','constants.bin'],cwd=p,check=True)
        rom=(conker/'conker.us.bin').read_bytes()
        orig=rom[0x643e4:0x64b48]
        pool=(p/'constants.bin').read_bytes()
        assert pool[0x100:0x104]==rom[0x23ce20:0x23ce24]
        assert pool[0x3c8:0x3cc]==rom[0x23d0e8:0x23d0ec]
        table=[0x15036f34+x-pos for x in struct.unpack_from('>177I',pool,0x104)]
        adjusted=[x+4*(x>=0x15036f34+168*4) for x in table]
        assert struct.pack('>177I',*adjusted)==rom[0x23ce24:0x23d0e8]
        addresses={'.rodata':0x80098260}
        bindings = {}
        for off, entries in relocs.items():
            if not pos <= off < pos+1888:
                continue
            ((kind, name),) = entries
            val = addresses[name] if name in addresses else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            if name=='.rodata':
                bindings[off-pos]=kind
            struct.pack_into('>I', body, off-pos, value+delta)
        assert len(bindings)==6
        # Retail branches to the instruction immediately after the delay slot.
        # The raw compiler falls through, executing the same profile assignment.
        words=list(struct.unpack('>472I',body))
        assert words[168]==0x2409000b
        crossing=0
        for i,x in enumerate(words[:168]):
            if x>>26==4 and i+1+(x&65535)>168:
                words[i]+=1
                crossing+=1
        assert crossing==22
        words.insert(168,0x10000001)
        assert struct.pack('>473I',*words)==orig
        dest.write_bytes(body)
        dest.with_suffix('.table').write_bytes(struct.pack('>177I',*table))


if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_64120.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native orientation dispatch cases and unguarded IDO owner passed')
