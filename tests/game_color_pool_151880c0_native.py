"""Exercise the five-slot color pool and check raw IDO output against the ROM."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
ColorEffectRecord15187EC0 D_800DF700[5];
s32 D_800DF7B4, D_800BE9E4 = 2;
f32 D_800BE9A4 = 1.0f;
u8 D_800A7390[8] = {60,6,100,6,40,55,6,90};
f32 D_800DF70C[45];
static s32 seed;
s32 func_151EF610(void){return seed++;}
f32 sinf(f32 x){__asm__("fsin":"=t"(x):"0"(x));return x;}
void bzero(void *p, int size){
    u8 *v=p;
    while(size-- > 0)*v++=0;
}
static int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}

static int main(void){
    s32 i, rgb[3];
    ColorEffectRecord15187EC0 *p=D_800DF700;
    if(sizeof(*p)!=36)return 1;
    func_151880C0();
    for(i=0;i<5;i++){
        if(func_15187EC0(i,0.25f,200,0,10,0,255,20)!=i)return 2;
    }
    if(func_15187EC0(0,0,0,0,0,0,0,0)!=-1)return 3;
    p[0].blend=0.5f;
    p[3].state.control.limit=1;
    p[3].blend=0.75f;
    func_151880C0();
    func_15187FC0(0,rgb);
    if(rgb[0]!=100 || rgb[1]!=127 || rgb[2]!=15)return 4;
    if(p[1].blend!=0.5f || p[1].state.progress.phase!=0.25f)return 5;
    if(p[2].blend!=1 || p[2].state.control.timer!=-8)return 6;
    if(p[3].blend!=1 || p[3].state.progress.step!=2 || p[3].state.control.limit!=0)return 7;
    if(p[4].currentRed!=200 || p[4].currentBlue!=10)return 8;
    p[2].state.progress.step=7;
    p[1].state.progress.phase=6.25f;
    func_151880C0();
    if(p[1].state.progress.phase>=0.25f || p[3].blend!=0.5f)return 9;
    func_151880C0();
    if(p[3].state.progress.step!=3 || p[3].state.control.timer!=31)return 10;
    func_151880C0();
    func_151880C0();
    if(p[2].state.control.timer!=60 || p[2].blend!=0 || p[2].state.progress.step!=0)return 11;
    p[2].state.control.timer=1;
    p[3].state.control.timer=1;
    func_151880C0();
    if(p[2].state.control.timer!=0 || p[3].state.control.limit!=0.5f)return 12;
    return p[3].state.progress.step!=0 || seed!=3;
}
"""

def check(source,conker):
    body=source.read_text()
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
        fn = funcs['func_151880C0']
        pos = fn['value']
        assert fn['size'] == 1864
        body = bytearray(text[pos:pos+1864])
        subprocess.run(['mips-linux-gnu-objcopy','-j','.rodata','-O','binary','owner.o','constants.bin'],cwd=p,check=True)
        rom=(conker/'conker.us.bin').read_bytes()
        orig=rom[0x1b5570:0x1b5cb8]
        assert (p/'constants.bin').read_bytes()[:4]==rom[0x24be58:0x24be5c]
        addresses={'.rodata':0x800a7398,'sinf':0x15047d60}
        bindings = {}
        for off, entries in relocs.items():
            if not pos <= off < pos+1864:
                continue
            ((kind, name),) = entries
            val = addresses[name] if name in addresses else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            if name=='.rodata':
                bindings[off-pos]=kind
            struct.pack_into('>I', body, off-pos, value+delta)
        assert len(bindings)==2
        assert body==orig and rom[0x1b5cb8:0x1b5cc0]==bytes(8)
        dest.write_bytes(body)


if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_1B5370.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native color effect cases and unguarded IDO owner passed')
