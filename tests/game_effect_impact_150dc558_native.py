"""Check the trail impact callback and require a direct 594-word IDO match."""
import subprocess
import tempfile
from pathlib import Path

HARNESS = r"""
s32 D_800BE9E4 = 1;
f32 D_800BE9A4 = 1, D_800A0CF0;
static int spray, impact, surface, sounds, fail;
static EffectActorDCEA0 a;
static EffectPointDCEA0 points[8];
static EffectPayloadDBD70 p;
s32 func_150ADA20(void){return 13;}
f32 func_150ADA68(void){return .5f;}
f32 func_151423D8(u8 angle){return 0;}
u8 *func_15167D84(void *ptr,s32 b,s32 c,s8 d,u8 channel,s32 owner) {
    EffectParticleDCEA0 *q=ptr;
    if(b || c || d!=-1 || channel!=7 || owner!=9 || q->kind!=18 || q->y!=1 || q->a!=255)__builtin_trap();
    spray++;
    return fail?NULL:(u8 *)ptr;
}
u8 *func_151DA6F8(void *pos,void *v,f32 scale,s16 duration,u8 mode,f32 time,s32 resource,
        u8 opaque,f32 f,f32 g,u8 fade,u8 selector,s32 extra,s16 x,s16 y,s32 val,u8 channel,s32 context){
    if(((OrientedEffectPosition *)pos)->y!=1 || mode!=(p.textureIndex==24?125:255) ||
       selector!=(p.textureIndex==24?7:2) || channel!=7 || context!=9 || x!=16 || y!=15)__builtin_trap();
    impact++;
    return NULL;
}
struct210 *func_1513C5B0(s32 ptr,s32 b,u8 c,u8 d,f32 x,f32 y,f32 z,f32 sx,f32 sy,u8 phase,
        u8 variation,s32 t,u8 alpha,s32 v){
    EffectDescriptor108E90 *q=(EffectDescriptor108E90 *)ptr;
    if(c!=5 || q->kind!=30 || q->lifetime!=100 || phase!=13 || variation!=2 || alpha!=255)__builtin_trap();
    surface++;
    return fail?NULL:(struct210 *)ptr;
}
u16 func_10010F30(s32 id,u16 vol,u8 pan,s16 a,u8 b){
    if(id!=443 || vol!=32767 || pan!=64 || a || b)__builtin_trap();
    sounds++;
    return 0;
}
int main(void);
void _start(void){int r=main(); __asm__ volatile("int $0x80"::"a"(1),"b"(r));}
int main(void){
    int head,n,hit,i;
    if(sizeof(*points)!=24 || sizeof(p)!=284 || (u8 *)&a.anchor-(u8 *)&a!=84 ||
       (u8 *)&a.payload-(u8 *)&a!=152 || (u8 *)&p.soundTimer-(u8 *)&p!=276)return 1;
    a.points=points;
    a.payload=&p;
    a.channel=7;
    a.owner=9;
    a.capacity=8;
    p.height=1;
    p.accelerationY=-1;
    p.impactRate=p.sprayRate=p.surfaceRate=3;
    for(head=0;head<8;head++)for(n=0;n<8;n++)for(hit=0;hit<=n;hit++)for(fail=0;fail<=1;fail++){
        int tail=(head+8-(hit?hit:n))%8;
        a.head=head;
        a.tail=(head+8-n)%8;
        a.count=n;
        p.field116=head%2?440:0;
        p.soundTimer=n%2;
        p.textureIndex=n%2?24:3;
        impact=spray=surface=sounds=0;
        p.impactCredit=p.sprayCredit=p.surfaceCredit=.5f;
        for(i=0;i<8;i++){
            points[i].x=i+1;
            points[i].y=hit && i==tail?1:5;
            points[i].velocityY=0;
        }
        if(func_150DC558(&a)!=1 || a.tail!=tail || a.count!=(hit?hit:n) || a.head!=head)return 2;
        if(impact!=(hit?3:0) || spray!=(hit?(fail?1:3):0) || surface!=spray)return 3;
        if(p.impactCredit!=.5f || p.sprayCredit!=.5f || p.surfaceCredit!=.5f)return 4;
        if(points[tail].alpha || points[(tail+1)%8].alpha!=63 || points[(tail+2)%8].alpha!=127 ||
            points[(tail+3)%8].alpha!=190)return 5;
        if(a.anchor.x!=(n?tail+1:0) || a.anchor.y!=(n?(hit?1:4):0))return 6;
        if(sounds!=head%2 || p.soundTimer!=(head%2?12:n%2))return 7;
    }
    return 0;
}
"""


def check(source, conker):
    text = source.read_text()
    body = text[:text.index('struct210 *func_1513C73C')]
    body += 'typedef struct { f32 x, y, z; } OrientedEffectPosition;\n'
    body += text[text.index('typedef struct {\n    f32 amplitudeX;'):text.index('} EffectPayloadDBD70;')+len('} EffectPayloadDBD70;')]
    body += '\n'+text[text.index('typedef struct {\n    f32 x, y, z, velocityY, width;'):text.index('\n}',text.index('s32 func_150DC558('))+2]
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
        fn = funcs['func_150DC558']
        pos = fn['value']
        assert fn['size'] == 2376
        body = bytearray(text[pos:pos+2376])
        for off, entries in relocs.items():
            if not pos <= off < pos+2376:
                continue
            ((kind, name),) = entries
            val = int(name.split('_')[1],16)
            delta = {'R_MIPS_HI16':(val+32768)>>16, 'R_MIPS_LO16':val&65535,
                     'R_MIPS_26':(val>>2)&0x3ffffff}[kind]
            value, = struct.unpack_from('>I', body, off-pos)
            struct.pack_into('>I', body, off-pos, value+delta)
        orig = (conker/'conker.us.bin').read_bytes()[0x109a08:0x10a350]
        assert body == orig
        dest.write_bytes(body)

if __name__ == '__main__':
    import sys
    conker = Path(__file__).resolve().parents[2]/'conker'
    source = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else conker/'src/game/generated_108E90.c'
    check(source, conker)
    compile_raw(source, conker, Path(sys.argv[1]))
    print('Native impact cases and unguarded IDO owner passed')
