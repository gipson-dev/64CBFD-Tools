"""Check profile selection, raw constants, jump offsets and the 32-bit actor ABI."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
u8 D_800903C8[4], D_80090414[4];
static u64 actor[24], resource[20];
static EffectRequestDBD70 request;
static EffectPayloadDBD70 payload;
static int mode, fail, lookups, allocations, copies;
u8 *func_15083E90(u8 n) {
    if(n!=6)__builtin_trap();
    lookups++;
    return mode?(u8 *)resource:NULL;
}
u8 *func_15147A80(void *r,s32 bytes,s32 stride,s32 a,s32 b,s32 c,s32 d,s32 e,void *p,u8 channel,s32 context) {
    if(bytes!=288 || stride!=24 || a!=4 || b!=4 || c!=4 || d || e || p || channel!=255 || context!=1)__builtin_trap();
    allocations++;
    request=*(EffectRequestDBD70 *)r;
    *(void **)((u8 *)actor+152)=&payload;
    return fail?NULL:(u8 *)actor;
}
void *memcpy(void *to,const void *from,u32 n) {
    u32 j;
    if(n!=284 || to!=&payload)__builtin_trap();
    copies++;
    for(j=0;j<n;j++)((u8 *)to)[j]=((const u8 *)from)[j];
    return to;
}
int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
int main(void) {
    int i;
    if(sizeof(request)!=28 || sizeof(payload)!=284)return 1;
    for(i=0;i<256;i++)for(mode=0;mode<3;mode++)for(fail=0;fail<2;fail++){
        int central=i>0 && i<5;
        int alloc=i<6 && (!central || mode);
        int ok=alloc && !fail;
        void *resourceTable=central?D_80090414:D_800903C8;
        *(u16 *)((u8 *)resource+132)=mode==1?6:7;
        lookups=allocations=copies=0;
        if(func_150DBD70(i)!=(ok?(u8 *)actor:NULL))return 2;
        if(lookups!=central || allocations!=alloc || copies!=ok)return 3;
        if(!alloc)continue;
        if(request.flags!=1 || request.type!=5 || request.capacity!=(central?30:25))return 4;
        if(request.lifetime!=(central?160:133))return 5;
        if(central && (request.x!=(i==1||i==4?650:-650) || request.z!=(i>2?650:-650) || request.y!=736))return 6;
        if(!ok)continue;
        if(payload.originX!=request.x || payload.originZ!=request.z)return 7;
        if(payload.resource90!=resourceTable || payload.resourceF4!=resourceTable)return 8;
        if(payload.height!=(central?(mode==1?498.f:-37.f):(i?90.f:40.4f)))return 9;
        if(payload.field116!=440 || payload.field118!=(central?110:120))return 10;
    }
    return 0;
}
"""


def check(source, conker):
    text = source.read_text()
    body = '#include <ultra64.h>\n' + text[text.index('typedef struct {\n    f32 x, y, z;\n    s16 lifetime;'):text.index('\n}', text.index('u8 *func_150DBD70(u8 selector)'))+2]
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
        subprocess.run(['./ido/cc', *flags, '-o', 'owner.o', 'owner.c'], cwd=p, check=True, capture_output=True)
        text, funcs, relocs = parse_object(p/'owner.o')
        fn = funcs['func_150DBD70']
        pos = fn['value']
        assert fn['size'] == 2020
        subprocess.run(['mips-linux-gnu-objcopy','-O','binary','-j','.rodata','owner.o','pool'],cwd=p,check=True)
        pool = (p/'pool').read_bytes()
        rom = (conker/'conker.us.bin').read_bytes()
        assert pool[24:] == rom[0x245718:0x2457b0]
        for i in range(6):
            offset, = struct.unpack_from('>I',pool,4*i)
            target, = struct.unpack_from('>I',rom,0x245700+4*i)
            assert offset-pos == target-0x150dbd70
        body = bytearray(text[pos:pos+2020])
        for off, entries in relocs.items():
            if not pos <= off < pos+2020:
                continue
            ((kind, name),) = entries
            val = 0x800a0c40 if name=='.rodata' else 0x10022ec0 if name=='memcpy' else int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            struct.pack_into('>I', body, off-pos, value+delta)
        orig = (conker/'conker.us.bin').read_bytes()[0x109220:0x109a08]
        assert sum(body[i:i+4] == orig[i:i+4] for i in range(0,2020,4)) == 416
        dest.write_bytes(body)

if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_108E90.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native effect cases and unguarded IDO owner passed')
