"""Check trail interpolation, point eviction, particle failure and expiry in a 32-bit harness."""
import csv
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
s32 D_800BE9E4 = 1;
f32 D_800BE9A4 = 1, D_800A0CF4 = .99999f;
static int calls, fail;
s32 func_150ADA20(void){return 0;}
f32 func_150ADA68(void){return .5f;}
f32 func_151423D8(u8 a){return 0;}
u8 *func_15167D84(void *ptr,s32 b,s32 c,s8 d,u8 channel,s32 owner) {
    EffectParticleDCEA0 *p=ptr;
    if(b || c || d!=-1 || channel!=7 || owner!=9 || p->kind!=18 || p->y!=11 || p->a!=255)__builtin_trap();
    calls++;
    return fail?NULL:(u8 *)ptr;
}
int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
static EffectActorDCEA0 a;
static EffectPointDCEA0 points[8];
static EffectPayloadDBD70 p;
int main(void) {
    int head,n,expire;
    if(sizeof(*points)!=24 || sizeof(p)!=284 || sizeof(EffectParticleDCEA0)!=56 ||
       (u8 *)&a.payload-(u8 *)&a!=152)return 1;
    a.points=points;
    a.payload=&p;
    a.channel=7;
    a.owner=9;
    a.capacity=8;
    a.x=8;
    a.y=11;
    p.initialVelocityY=2;
    p.pointAlpha=201;
    p.particleRate=3;
    for(head=0;head<8;head++)for(n=0;n<=3;n++)for(expire=0;expire<2;expire++)for(fail=0;fail<2;fail++){
        a.head=head;
        a.tail=(head+1)%8;
        a.count=7;
        a.flags=7;
        a.emitting=1;
        p.field118=1-expire;
        p.pointCredit=n+1;
        p.particleCredit=.5f;
        p.originX=0;
        calls=0;
        if(func_150DCEA0(&a)!=1 || a.head!=(head+n)%8 || a.tail!=(head+n+1)%8 || a.count!=7)return 2;
        if(calls!=n*(fail?1:3) || p.particleCredit!=.5f || p.pointCredit!=1)return 3;
        if(a.flags!=(expire?5:7) || a.emitting==expire)return 4;
        if(expire && (points[(a.head+7)%8].alpha || points[(a.head+6)%8].alpha!=63 ||
           points[(a.head+5)%8].alpha!=127 || points[(a.head+4)%8].alpha!=190))return 5;
        if(n && (points[head].x!=0 || points[head].y!=13 || (!expire && points[head].alpha!=201)))return 6;
        if(n==3 && (points[(head+2)%8].x!=4 || p.originX!=6))return 7;
    }
    return 0;
}
"""


def check(source, conker):
    text = source.read_text()
    body = '#include <ultra64.h>\ns32 func_150ADA20(void);\nf32 func_150ADA68(void);\n'
    body += 'typedef struct { f32 x, y, z; } OrientedEffectPosition;\n'
    if 'extern f32 D_800A0CF0;' in text:
        text = text[:text.index('extern f32 D_800A0CF0;')] + text[text.index('/* Interpolate the emitter path'):]
    body += text[text.index('typedef struct {\n    f32 amplitudeX;'):text.index('} EffectPayloadDBD70;')+len('} EffectPayloadDBD70;')]
    body += '\n'+text[text.index('typedef struct {\n    f32 x, y, z, velocityY, width;'):text.index('\n}',text.index('s32 func_150DCEA0('))+2]
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        (p/'probe.c').write_text(body+HARNESS)
        for opt in ('-O0', '-O2', '-O3'):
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
        fn = funcs['func_150DCEA0']
        pos = fn['value']
        with (conker / 'retail_word_patches.us.csv').open(newline='') as stream:
            assert not any(row['function'] == 'func_150DCEA0' for row in csv.DictReader(stream))
        assert fn['size'] == 1952
        body = bytearray(text[pos:pos+1952])
        bound = 0
        for off, entries in relocs.items():
            if not pos <= off < pos+len(body):
                continue
            bound += 1
            ((kind, name),) = entries
            val = int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            struct.pack_into('>I', body, off-pos, value+delta)
        orig = (conker/'conker.us.bin').read_bytes()[0x10a350:0x10aaf0]
        assert bound == 28
        assert body == orig
        dest.write_bytes(body)

if __name__ == '__main__':
    import sys
    if not __debug__:
        raise SystemExit('Enable assertions')
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_108E90.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native trail cases and unguarded IDO owner passed')
