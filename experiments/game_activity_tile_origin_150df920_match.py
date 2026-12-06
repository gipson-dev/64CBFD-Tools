"""Activity-controlled tile origins and the actual two-compiler, four-stage owner route.

Requires the frozen local baseline and licensed ROM; outputs go to a new
owned task child. Unchanged callers/providers receive no matching credit.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,os,re,shlex,struct,subprocess,sys
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
from tools.experiments.game_actor_state_tick_integration import symbol_rows,elf_slot_offset
TOOLROOT=Path(__file__).resolve().parents[1]
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',TOOLROOT.parent)).resolve();C=R/'conker'
MANIFEST=json.loads(Path(__file__).with_name('game_activity_tile_origin_150df920_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_ACTIVITY_TILE_150DF920_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_150DF920';SRC='conker/src/game/generated_10CD70.c';ENTRY=0x150df920;OWNER='generated_10CD70'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={name:row[1]for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if name}
BODY='#include "structs.h"\nextern s32 D_800B0E00[2];\nextern u8 D_800D9950[];\nextern s32 D_800BE9E4;\nvoid func_151749A0(s32 timerLimit, s32 counterLimit);\nu8 *func_15083E90(u8 selector);\nvoid func_150A2864(u32 effectSlot, s32 disabled);\nvoid func_150A3444(s32 effectSlot, s16 x, s16 y, s16 z);\n\n/* Update linked effect origins and the three activity-controlled tile origins. */\nvoid func_150DF920(s32 view) {\n    struct127 *actor;\n    Gfx *commands;\n    u8 *fade;\n    s32 i, selector, effectSlot, enabled, cursor;\n    s32 opcode;\n    f32 x, y, z;\n    s32 ix, iy, iz;\n    u32 upper, lower, word;\n\n    if (view != 0) return;\n    func_151749A0(5, 4);\n    selector = 6;\n    effectSlot = 3;\n    for (i = 0; i < 2; i++) {\n        actor = (struct127 *)func_15083E90((u8)selector);\n        selector = 7;\n        if (actor != NULL) {\n            func_150A2864(effectSlot, 0);\n            y = actor->y_position + 200.0f;\n            x = actor->x_position;\n            z = actor->z_position;\n            ix = (s32)x;\n            iy = (s32)y;\n            iz = (s32)z;\n            func_150A3444(effectSlot, (s16)ix, (s16)iy, (s16)iz);\n            effectSlot = 4;\n        } else {\n            func_150A2864(effectSlot, 1);\n            effectSlot = 4;\n        }\n    }\n    /* Keep the list selected after the two actor updates for all three slots. */\n    commands = (Gfx *)D_800B0E00[0];\n    fade = D_800D9950;\n    for (i = 0; i < 3; i++, fade++) {\n        enabled = func_150DF8C0(i);\n        if (enabled) {\n            if (*fade < 96) {\n                /* The retail fade narrows to a byte before its upper clamp. */\n                *fade = (u32)*fade + (u32)D_800BE9E4;\n                if (*fade > 96) *fade = 96;\n            }\n        } else {\n            *fade = 0;\n        }\n        /* SDK command bytes use the original signed, big-endian layout. */\n        cursor = -1;\n        do {\n            cursor++;\n            opcode = ((Gfx *)((u32)commands + ((u32)cursor << 3)))->dma.cmd;\n            while (opcode != -3 && opcode != -33) {\n                cursor++;\n                opcode = ((Gfx *)((u32)commands + ((u32)cursor << 3)))->dma.cmd;\n            }\n            if (opcode == -33) {\n                cursor = -1;\n                break;\n            }\n        } while (commands[cursor].words.w1 !=\n                 0x02000000U + ((u32)i << 24));\n        if (cursor != -1) {\n            while (((Gfx *)((u32)commands + ((u32)cursor << 3)))->dma.cmd != -14) cursor++;\n            if (cursor != -1) {\n                if (enabled) {\n                    word = commands[cursor].words.w0;\n                    upper = (word >> 12) & 0xFFF;\n                    lower = word & 0xFFF;\n                    lower += (*fade / 16) * (u32)D_800BE9E4;\n                } else {\n                    upper = lower = 2;\n                }\n                commands[cursor].words.w0 = 0xF2000000U |\n                    ((upper & 0xFFF) << 12) | (lower & 0xFFF);\n            }\n        }\n    }\n}\n'
def original_body():
    text=(B/SRC).read_text();a,b=function_span(text,FN);return text[a:b]

def recover(body):
    text=(B/SRC).read_text();a,b=function_span(text,FN);return text[:a]+body+text[b:]

def compile_actual(source,label):
    where=O/(label+'-make');target=where/'src/game/generated_10CD70.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    commands=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];assert len(commands)==4 and all(row[0]=='../ido/ido5.3_recomp/cc'for row in commands[:2]),commands
    assert '-DRETAIL_FUNC_150DFCA8'not in commands[0]and '-DRETAIL_FUNC_150DFCA8'in commands[1]
    actual=[]
    for index,command in enumerate(commands[:2]):
        assert all(flag in command for flag in('-O2','-g3','-mips2','-o32'))and not any('-Wo,'in x for x in command);args=[source.relative_to(C).as_posix()if a=='src/game/generated_10CD70.c'else a for a in command]
        q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-'+str(index)+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,(q.returncode,q.stderr[-2000:]);actual.append(args)
    (O/(label+'-commands.json')).write_text(json.dumps([*actual,*commands[2:]],indent=2)+'\n');return Path(str(target)+'.compact')

def screen(body,label):
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>172I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=172,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row


def prepare_run():
    assert not O.exists()and O.parent==(R/BUILD).resolve(),('Output must be a new owned task child',str(O))
    def live(item):name,allowed=item;assert sha(R/name)in allowed,('Live input drift',name)
    def tool(item):name,digest=item;assert sha(TOOLROOT/name)==digest,('Tools input drift',name)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for name,digest in MANIFEST['required_frozen_inputs'].items():assert sha(B/name)==digest,('Frozen input drift',name)
    O.mkdir();master=(B/'conker/asm/10CD70.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN)
    (O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x10cdd0:0x10d080]
    assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    elf=(B/'conker/build/conker.us.elf').read_bytes()
    for name,va,offset,words in (('caller',0x151749f8,0x1a1ea8,43),('timer',0x151749a0,0x1a1e50,22),('activity',0x150df8c0,0x10cd70,24),('table',0x8008cd04,0x2317c4,28)):
        span=rom[offset:offset+4*words];at=elf_slot_offset(elf,va,len(span));assert elf[at:at+len(span)]==span
        (O/('original-'+name+'.bin')).write_bytes(span)
    before=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(before.read_bytes())
    (O/'before-owner-motion.o').write_bytes(Path(str(before).replace('.o.compact','.o.motion.compact')).read_bytes())
    screen(BODY,'selected')
    from tools.tests import game_activity_tile_origin_150df920_normalize as normalize
    from tools.tests import game_activity_tile_origin_150df920_proof as proof
    from tools.tests import game_activity_tile_origin_150df920_objects as objects
    objects.original();normalize.main();proof.main();objects.main()
    assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
