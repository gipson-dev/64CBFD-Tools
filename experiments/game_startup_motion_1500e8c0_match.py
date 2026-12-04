"""Reconstruct the complete startup callback without changing shared declarations."""
from pathlib import Path
import hashlib,json,os,re,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();BUILD='conker/build/game-startup-motion-preset-1500e8c0-n225-private';B=R/BUILD/'baseline';O=Path(os.environ['CBFD_STARTUP_MOTION_OUT']).resolve();sys.path.insert(0,str(R))
from tools.experiments.game_remaining_donor_candidates import compile_owner,function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.pad_generated_object import parse_object
from tools.tests.game_owner_pool import normalized_pools
FN='func_1500E8C0';SRC='conker/src/game_3BA70.c';FLAGS=('-O2','-g3');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
DECLS='/* The copy provider reads this aligned descriptor through memcpy only. */\ntypedef struct {\n    u8 retained00[0x08];\n    f32 positionX;\n    f32 positionY;\n    f32 positionZ;\n    f32 velocityX;\n    f32 velocityY;\n    f32 velocityZ;\n    u8 retained20[0x30];\n} MotionEffectDescriptor15189900;\n\ntypedef struct {\n    u16 field00;\n    u16 field02;\n    s16 field04;\n    u16 field06;\n    f32 positionX;\n    f32 positionY;\n    f32 positionZ;\n    f32 velocityX;\n    f32 velocityY;\n    f32 velocityZ;\n    f32 field20;\n    f32 field24;\n    f32 field28;\n    f32 field2C;\n    f32 field30;\n    f32 field34;\n    s16 field38;\n    s16 field3A;\n    f32 field3C;\n    f32 field40;\n    s16 field44;\n    s16 field46;\n    s32 field48;\n    s32 field4C;\n} StartupMotionFields1500E8C0;\n\nvoid func_15189900(MotionEffectDescriptor15189900 *, u8);\n\n/* Stage both startup channels, submit the motion preset and start its sound. */\n'
BODY='void func_1500E8C0(void) {\n    StartupMotionFields1500E8C0 preset;\n    s32 soundPosition;\n\n    func_15195AA8(D_800B0E00[0], D_800902E8, 0, -1, 0, 0, 0, -6);\n    func_15195AA8(D_800B0E04, D_800902E8, 0, -1, 0, 1, 0, -6);\n    preset.field28 = D_80096210;\n    preset.field30 = 5.0f;\n    preset.field34 = 6.0f;\n    preset.field20 = 8.0f;\n    preset.field24 = 7.0f;\n    preset.field2C = preset.velocityY = preset.velocityX = 0.0f;\n    preset.field48 = 3;\n    preset.field4C = 2;\n    preset.field00 = 0x34;\n    preset.field02 = 0x12;\n    preset.field04 = -0x28;\n    preset.field06 = 0xF;\n    preset.field38 = 0x9B;\n    preset.field3A = 0x64;\n    preset.field44 = 0x29;\n    preset.field46 = 0x29;\n    preset.positionZ = 400.0f;\n    preset.field3C = D_80096214;\n    preset.field40 = D_80096218;\n    preset.positionX = 800.0f;\n    preset.positionY = D_8009621C;\n    preset.velocityZ = 900.0f - preset.positionZ;\n    func_15189900((MotionEffectDescriptor15189900 *)&preset, 1);\n    if (D_800BE9F0 == 6) {\n        soundPosition = 52;\n    } else {\n        soundPosition = 7;\n    }\n    func_1000FA64(0x61F, (s16)soundPosition, 0, 0, 12000, 1000, 400,\n                  (s32)func_1000EF40, NULL, 0, 72, 0);\n}'

def recover(body=BODY,decls=DECLS):
    text=(B/SRC).read_text();assert text.count('s32 func_1500E8C0();')==1;text=text.replace('s32 func_1500E8C0();','void func_1500E8C0(void);')
    text=text.replace('/* Non-matching C placeholders for asm/nonmatchings/game_3BA70/func_1500E8C0.s. */\n','')
    a,b=function_span(text,FN);assert text[a:b]=='s32 func_1500E8C0() {\n    return 0;\n}'
    suffix=text[b:];start=suffix.index('// NON-MATCHING: fair bit to figure out');end=suffix.index('\nvoid func_1500EAA0',start);assert all(not line or line.startswith('//')for line in suffix[start:end].splitlines());suffix=suffix[:start]+suffix[end:]
    return text[:a]+decls+body+suffix

def screen(body,label,decls=DECLS):
    source=recover(body,decls);assert not(O/(label+'.o')).exists();(O/(label+'-source.c')).write_bytes(source.encode());obj,diag=compile_owner(R,O,source,label,flags=FLAGS)
    raw,refs=payload(obj,FN);truth,tr=payload(O/'original-target.o',FN);before,after=parse_object(O/'before.o'),parse_object(obj);names=set(before[1])|set(after[1]);changed=[n for n in names if n!=FN and(n not in before[1]or n not in after[1]or payload(O/'before.o',n)!=payload(obj,n))]
    row=dict(label=label,flags=list(FLAGS),words=len(raw)//4,retail_words=120,frame=-struct.unpack_from('>h',raw,2)[0]if raw[:2]==b'\x27\xbd'else 0,raw_exact=(raw,refs)==(truth,tr),word_differences=sum(a!=b for a,b in zip(struct.iter_unpack('>I',raw),struct.iter_unpack('>I',truth))),bindings=refs,retail_bindings=tr,changed_default_neighbors=sorted(changed),pools_fixed=normalized_pools(O/'before.o')==normalized_pools(obj),diagnostics_bytes=len(diag),source_sha256=sha(O/(label+'-source.c')),raw_object_sha256=sha(obj),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_bytes((json.dumps(row,indent=2)+'\n').encode());(O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));print(json.dumps({k:v for k,v in row.items()if k not in('bindings','retail_bindings')}),flush=True);return row

def prepare_run():
    manifest=json.loads(Path(__file__).with_name('game_startup_motion_1500e8c0_manifest.json').read_bytes())
    assert not O.exists() and O.parent==(R/BUILD).resolve()
    for path,allowed in manifest['live_inputs'].items():assert sha(R/path)in allowed,('Live input drift',path)
    for path,digest in manifest['task_files'].items():assert sha(Path(__file__).resolve().parents[1]/path)==digest
    O.mkdir()
    original=R/manifest['assembly'];assert sha(original)==manifest['assembly_sha256'];(O/'original-target.s').write_bytes(original.read_bytes())
    rom=(R/'conker/conker.us.bin').read_bytes();(O/'original-target.bin').write_bytes(rom[0x3bd70:0x3bf50]);(O/'original-callback-window.bin').write_bytes(rom[0x3b9ec:0x3ba1c])
    (O/'before-padded-owner.o').write_bytes((B/'conker/build/src/game_3BA70.c.o').read_bytes())
    header=(B/'conker/include/variables.h').read_bytes();assert header.count(b'extern s32 D_80096210;')==1
    (O/'candidate-variables.h').write_bytes(header.replace(b'extern s32 D_80096210;',b'extern f32 D_80096210;'))
    compile_owner(R,O,(B/SRC).read_text(),'before',flags=FLAGS)
    asm='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text();asm=asm.replace('endlabel '+FN,'.size '+FN+',.-'+FN)
    (O/'original-target-qualified.s').write_text(asm)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(O/'original-target.o'),str(O/'original-target-qualified.s')],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not q.stderr
    private=recover().replace('#include "variables.h"','#include "'+(O/'candidate-variables.h').relative_to(R/'conker').as_posix()+'"')
    (O/'candidate23-zero-chain-source.c').write_text(private)
    from tools.tests import game_startup_motion_1500e8c0_objects as objects
    objects.main()
    assert sha(O/'selected-source.c')==manifest['selected_source_sha256'] and sha(O/'selected-generic.o')==manifest['padded_owner_sha256']
    assert sha(O/'selected-guards.csv')==manifest['selected_guards_sha256']

if __name__=='__main__':prepare_run()
