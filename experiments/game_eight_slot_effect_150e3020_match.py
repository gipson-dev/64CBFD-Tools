"""Compile one complete typed constructor under its unchanged retail profile."""
from pathlib import Path
import hashlib,json,os,struct,subprocess,sys
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',Path(__file__).resolve().parents[2])).resolve();BUILD='conker/build/game-eight-slot-effect-constructor-150e3020-n224-private';B=R/BUILD/'baseline';O=Path(os.environ.get('CBFD_EIGHT_SLOT_OUT',R/BUILD/'focused-replay')).resolve();sys.path.insert(0,str(R))
from tools.experiments.game_remaining_donor_candidates import compile_owner,function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.pad_generated_object import parse_object
from tools.tests.game_owner_pool import normalized_pools
FN='func_150E3020';SRC='conker/src/game/generated_1104D0.c';FLAGS=('-O2','-g3');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
DECLS='''typedef struct {
    Generated1104D0Actor header;
    f32 target[3];
    f32 soundPosition[3];
    f32 step;
    f32 initialY;
    s32 context;
    s32 kind;
    s32 timer;
    u8 slot;
    u8 reserved49;
    u16 soundHandle;
    f32 field4C;
    f32 field50;
    f32 field54;
    u8 reserved58[0x14];
    s32 field6C;
    u8 field70;
    u8 field71;
    u8 reserved72[2];
    s32 field74;
    s32 field78;
    s16 selector;
    u8 reserved7E[2];
} SlotEffect150E3020;

void *func_15167A68(s32, s32, s32, s32, u8, u8);
extern f32 D_800A1030;

'''
BODY='''/* Initialize an effect and use its first free slot, retaining the full-table fallback. */
s32 func_150E3020(s32 x, s32 y, s32 z, s32 targetX, s32 targetY, s32 targetZ,
                  s32 kind, f32 step, s32 context, f32 soundX, f32 soundY,
                  f32 soundZ, s32 field78, s16 selector) {
    SlotEffect150E3020 *effect;
    s32 i;

    effect = func_15167A68(0x27, 0, 0x80, 1, 255, 1);
    if (effect == NULL) {
        return 0;
    }
    effect->field4C = 0.0f;
    effect->field50 = 0.0f;
    effect->field54 = D_800A1030;
    effect->field6C = 0;
    effect->field70 = 0;
    effect->field71 = 0;
    effect->field74 = 0;
    effect->selector = selector;
    effect->field78 = field78;
    effect->header.x = (f32)x;
    effect->header.y = (f32)y;
    effect->header.z = (f32)z;
    effect->target[0] = (f32)targetX;
    effect->target[1] = (f32)targetY;
    effect->target[2] = (f32)targetZ;
    effect->soundPosition[0] = soundX;
    effect->soundPosition[1] = soundY;
    effect->soundPosition[2] = soundZ;
    effect->step = step;
    effect->initialY = (f32)y;
    effect->context = context;
    effect->kind = kind;
    effect->timer = 0;
    effect->soundHandle = 0;
    for (i = 0; i < 8; i++) {
        if (D_800D99D0[i] == NULL) {
            D_800D99D0[i] = &effect->header;
            effect->slot = i;
            return (s32)effect;
        }
    }
    effect->slot = 0;
    return (s32)effect;
}'''

def recover(body=BODY,decls=DECLS):
    text=(B/SRC).read_text();a,b=function_span(text,FN);assert text[a:b].endswith('{\n    return 0;\n}')
    return text[:a]+decls+body+text[b:]

def screen(body,label,decls=DECLS):
    source=recover(body,decls);assert not(O/(label+'.o')).exists();(O/(label+'-source.c')).write_bytes(source.encode());obj,diag=compile_owner(R,O,source,label,flags=FLAGS)
    raw,refs=payload(obj,FN);truth,tr=payload(O/'original-target.o',FN);before,after=parse_object(O/'before.o'),parse_object(obj);names=set(before[1])|set(after[1]);changed=[n for n in names if n!=FN and(n not in before[1]or n not in after[1]or payload(O/'before.o',n)!=payload(obj,n))]
    row=dict(label=label,flags=list(FLAGS),words=len(raw)//4,retail_words=122,frame=-struct.unpack_from('>h',raw,2)[0]if raw[:2]==b'\x27\xbd'else 0,raw_exact=(raw,refs)==(truth,tr),word_differences=sum(a!=b for a,b in zip(struct.iter_unpack('>I',raw),struct.iter_unpack('>I',truth))),bindings=refs,retail_bindings=tr,changed_neighbors=sorted(changed),pools_fixed=normalized_pools(O/'before.o')==normalized_pools(obj),diagnostics_bytes=len(diag),source_sha256=sha(O/(label+'-source.c')),raw_object_sha256=sha(obj),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_bytes((json.dumps(row,indent=2)+'\n').encode());(O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));print(json.dumps({k:v for k,v in row.items()if k not in('bindings','retail_bindings')}),flush=True);return row

def main():
    m=json.loads(Path(__file__).with_name('game_eight_slot_effect_150e3020_manifest.json').read_bytes());assert sha(R/SRC)in(m['before_source_sha256'],m['selected_source_sha256'])and not(O/'before.o').exists();compile_owner(R,O,(B/SRC).read_text(),'before',flags=FLAGS)
    asm='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text();asm=asm.replace('endlabel '+FN,'.size '+FN+',.-'+FN);(O/'original-target-qualified.s').write_bytes(asm.encode());q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(O/'original-target.o'),str(O/'original-target-qualified.s')],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not q.stderr,q.stderr;assert len(payload(O/'original-target.o',FN)[0])==488
    screen(BODY,'candidate01-typed')

def prepare_run():
    """Use a fresh output and the independently verified frozen-before bank."""
    manifest=json.loads(Path(__file__).with_name('game_eight_slot_effect_150e3020_manifest.json').read_bytes())
    assert not O.exists()and O.parent==(R/BUILD).resolve()
    assert sha(B/SRC)==manifest['before_source_sha256']
    assert sha(R/SRC)in(manifest['before_source_sha256'],manifest['selected_source_sha256'])
    for name,key in(('conker/Makefile','Makefile_sha256'),('conker/retail_word_patches.us.csv','guard_ledger_sha256'),('conker/conker.us.bin','rom_sha256')):assert sha(R/name)==manifest[key]
    toolroot=Path(__file__).resolve().parents[1]
    for name,digest in manifest['task_files'].items():assert sha(toolroot/name)==digest,('Task drift',name)
    O.mkdir();original=(B/'conker/asm/1104D0.s').read_text();a=original.index('glabel '+FN+'\n');b=original.index('endlabel '+FN,a)+len('endlabel '+FN)
    (O/'original-target.s').write_bytes((original[a:b]+'\n').encode());assert sha(O/'original-target.s')==manifest['original_assembly_sha256']
    (O/'before-padded-owner.o').write_bytes((B/'conker/build/src/game/generated_1104D0.c.o').read_bytes())
    main()
    from tools.tests import game_eight_slot_effect_150e3020_objects as objects
    objects.main()

if __name__=='__main__':prepare_run()
