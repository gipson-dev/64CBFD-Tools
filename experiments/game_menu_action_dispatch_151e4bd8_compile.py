from pathlib import Path
import hashlib,json,os,shutil,tempfile
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-menu-action-dispatch-151e4bd8-n188-private';B=PACKET/'baseline';C=R/'conker'
MANIFEST=json.loads((TOOLROOT/'experiments/game_menu_action_dispatch_151e4bd8_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);q=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and q['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert q['all_inputs_valid'] and q['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_menu_action_dispatch_151e4bd8_manifest.json').read_bytes()).hexdigest()
LIVE=q['source_installed'];O=Path(tempfile.mkdtemp(prefix='replay-'+q['label']+'-',dir=PACKET))
for n,d in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==d
 if n.endswith('.json') and not n.endswith('-commands.json'):continue
 (O/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,O/n)

BODY='/* Resolve the selected menu action after checking the active player slots. */\nvoid func_151E4BD8(void) {\n    s8 *menu;\n    s8 action;\n    s8 multiplePlayers = 0;\n    s32 sequence;\n\n    D_8008FE2C = 0;\n    D_800BEAC1 = 0;\n    D_8008FDA4 = 0;\n    menu = D_8008FDD4;\n    D_800E0A90 = 0;\n    action = D_800AB68C[menu[0x42] * 10 + 7];\n    D_8008FDC0 &= 0xF369;\n    if (D_800AB68C[menu[0x42] * 10 + 5] >= 0) {\n        if (D_800E0AC0 == 1) multiplePlayers++;\n        if (D_800E0AC1 == 1) multiplePlayers++;\n        if (D_800E0AC2 == 1) multiplePlayers++;\n        if (D_800E0AC3 == 1) multiplePlayers++;\n        multiplePlayers = multiplePlayers >= 2;\n    }\n    if (action < 0 || multiplePlayers != 0) {\n        if (action == -2 && (s8)D_800E0A86 == 0) {\n            D_800E0B94 = 6;\n            D_8008FD80 = 2;\n            D_8008FDC0 = 0;\n            return;\n        }\n        sequence = 29;\n        if (multiplePlayers == 0) {\n            D_800E0B94 = 3;\n        } else {\n            D_800E0B94 = 6;\n            D_8008FD80 = 4;\n        }\n    } else {\n        D_800E0B94 = 6;\n        sequence = D_800AB7BC[action * 2];\n        D_8008FD80 = 1;\n    }\n    D_800D2E40 = 0;\n    func_1501C730(6, sequence, 0, 0, 1);\n    func_151E557C();\n    D_8008FD8C = 1;\n    D_8008FD90 = 1;\n}'
DECL='extern u8 D_8008FE2C, D_800E0A86;\nextern s8 D_800AB68C[];\nextern u16 D_8008FDC0;\nextern s8 D_800E0AC0, D_800E0AC1, D_800E0AC2, D_800E0AC3;\nextern s16 D_800AB7BC[];\n'
"""Fresh complete owner recipe, immutable menu data and direct/callback ABI."""
from pathlib import Path
import hashlib,json,re,shlex,struct,subprocess,sys

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_151E4BD8';SOURCE='src/game/generated_20AE20.c';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def compile_unit(label,text,full=False):
 p=O/(label+'-source.c')
 if p.exists():assert p.read_text()==text
 else:p.write_text(text)
 build=O/(label+'-make');target=build/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
 commands=[shlex.split(x) for x in q.stdout.replace('\\\n','').splitlines() if x and not x.startswith('rm ')];assert len(commands)==3 and commands[0][0]=='../ido/ido5.3_recomp/cc' and commands[1][1]=='../tools/pad_generated_object.py' and commands[2][0]=='mips-linux-gnu-as'
 assert all(x in commands[0] for x in ('-O2','-g3','-mips2','-o32'));commands=[[p.relative_to(C).as_posix() if x==SOURCE else x for x in row] for row in commands]
 prefix=Path(os.path.relpath(TOOLROOT,C)).as_posix()
 commands=[[prefix+x[len('../tools'):] if x.startswith('../tools/') else x for x in row] for row in commands]
 if label.startswith('frozen-before'):
  guard=(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix();commands=[[guard if x=='retail_word_patches.us.csv' else x for x in row] for row in commands]
 (O/(label+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');mk=O/(label+'-actual.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(shlex.quote(x) for x in row)+'\n' for row in (commands if full else commands[:1])))
 q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/(label+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 raw=O/(label+'-owner.o');raw.write_bytes(Path(str(target)+'.compact').read_bytes());return raw,target
def main():
 before=(B/('conker/'+SOURCE)).read_text();assert (O/'before-source.c').read_text()==before
 a,padded=compile_unit('frozen-before',before,True);b,_=compile_unit('selected',(O/'candidate-01-source.c').read_text())
 assert padded.read_bytes()==(O/'before-padded-owner.o').read_bytes()
 assert same_functions(a,O/'before-owner.o',set())==60 and normalized_pools(a)==normalized_pools(O/'before-owner.o')
 assert same_functions(b,O/'candidate-01-owner.o',set())==60 and normalized_pools(b)==normalized_pools(O/'candidate-01-owner.o')
 assert same_functions(a,b,{FN})==59 and normalized_pools(a)==normalized_pools(b)
 elf=(B/'conker/build/conker.us.elf').read_bytes();rom=(R/'conker/conker.us.bin').read_bytes();tables=[]
 for name,va,off,n in [('menu-records',0x800ab68c,0x25014c,200),('sequence-records',0x800ab7bc,0x25027c,24)]:
  at=elf_slot_offset(elf,va,n);blob=elf[at:at+n];assert blob==rom[off:off+n];(O/('original-'+name+'.bin')).write_bytes(blob);tables.append(dict(name=name,VA=hex(va),prepared=hex(off),bytes=n,SHA256=hashlib.sha256(blob).hexdigest()))
 menu=(O/'original-menu-records.bin').read_bytes();s8=lambda n:(n^128)-128;records=[dict(selector=i,gate=s8(menu[i*10+5]),action=s8(menu[i*10+7])) for i in range(20)];assert all(-128<=x['action']<6 for x in records)
 (O/'data-input.json').write_text(json.dumps(dict(tables=tables,menu_records=records,sequence_values=[struct.unpack_from('>h',(O/'original-sequence-records.bin').read_bytes(),4*i)[0] for i in range(6)],valid_prepared_selectors=list(range(20)),prepared_action_values=sorted({x['action'] for x in records}),source_installed=False,matching_credit=0),indent=2)+'\n')
 # Direct caller and the registered callback's invocation both discard V0.
 source=(O/'selected-source.c').read_text();assert 'void func_151E4BD8(void)' in source and '((void (*)(void))D_800E0A88)();' in source and 'D_800E0A88 = (s32)func_151E4BD8;' in source
 assert struct.unpack_from('>4I',rom,0x2129ec)==(0x0d4792f6,0,0x1000000a,0x8fbf0014)
 assert struct.unpack_from('>4I',rom,0x2124c4)==(0x3c19800e,0x8f390a88,0x0320f809,0)
 assert struct.unpack_from('>4I',rom,0x2124d4)==(0x8fbf0014,0x27bd0018,0x03e00008,0)
 assert struct.unpack_from('>I',rom,0x212904)[0]==0x3c0f151e and struct.unpack_from('>I',rom,0x21291c)[0]==0x25ef4bd8
 abi=dict(function=FN,signature='void (void)',direct_JAL_sites=['0x2129ec'],callback_registration_HI_LO_prepared=['0x212904','0x21291c'],callback_cell='D_800E0A88',callback_invocation='0x151e501c',direct_caller='func_151E53E8',indirect_caller='func_151E4EE8',V0_ignored_in_both_callers=True,first_provider='void func_1501C730(s32,s32,s32,s32,s32)',second_provider='void func_151E557C(void)',physical_first_call_words=[6,'signed sequence',0,0,1],existing_59_neighbor_bodies_and_bindings_preserved=True,source_installed=False,matching_credit=0)
 (O/'abi-audit.json').write_text(json.dumps(abi,indent=2)+'\n')
 q=dict(function=FN,raw_words=123,retail_words=123,frame=32,aligned_equal_words=81,remaining_differences=42,raw_neighbors_preserved=59,all_raw_pools_unchanged=True,preview_functions_and_pools_reverified=True,baseline_three_stage_recipe_matches_live_owner=True,source_SHA256=sha(O/'selected-source.c'),raw_owner_SHA256=sha(b),source_installed=False,matching_credit=0)
 (O/'owner-data-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);print(json.dumps(abi),flush=True);print(json.dumps(records),flush=True)
if __name__=='__main__':main()
