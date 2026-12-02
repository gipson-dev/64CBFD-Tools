from pathlib import Path
import hashlib,json,os,shutil,tempfile
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-object-setup-mode-15083384-n187-private';B=PACKET/'baseline';C=R/'conker'
MANIFEST=json.loads((TOOLROOT/'experiments/game_object_setup_mode_15083384_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);q=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and q['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert q['all_inputs_valid'] and q['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_object_setup_mode_15083384_manifest.json').read_bytes()).hexdigest()
LIVE=q['source_installed'];O=Path(tempfile.mkdtemp(prefix='replay-'+q['label']+'-',dir=PACKET))
for n,d in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==d
 if n.endswith('.json') and not n.endswith('-commands.json'):continue
 (O/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,O/n)

BODY='/* Apply setup-mode flags and request the corresponding animation.\n * The linked object is accessed as an opaque writable byte view at0x1B2.\n */\nvoid func_15083384(struct127 *object, s32 setupId) {\n    s32 animation = -1;\n    s32 difference, group;\n\n    switch (setupId) {\n        case 37:\n        case 38:\n            if (object->unk31C != 0) {\n                ((u8 *)object->unk31C)[0x1B2] = 1;\n            }\n            break;\n        case 9:\n            object->unk94 |= 2;\n            break;\n        case 13:\n            animation = 0x76;\n            break;\n        case 14:\n            animation = 0x78;\n            break;\n        case 15:\n            animation = 0x77;\n            object->unk94 |= 2;\n            break;\n        case 29: case 30: case 31: case 32:\n            difference = setupId - 29;\n            object->unk94 = 0x1E;\n            if (difference < 2) {\n                object->unk94 &= ~0x14;\n            } else {\n                object->unk94 &= ~8;\n            }\n            if ((difference >> 1) != 0) {\n                object->unk94 &= ~2;\n            }\n            break;\n        case 17: case 18: case 19: case 20:\n        case 21: case 22: case 23: case 24:\n        case 25: case 26: case 27: case 28:\n            group = (setupId - 17) >> 2;\n            object->unk94 = 0x3E;\n            switch (group) {\n                case 0: object->unk94 &= ~4; break;\n                case 1: object->unk94 &= ~8; break;\n                case 2: object->unk94 &= ~0x10; break;\n            }\n            switch (setupId - (group << 2) - 17) {\n                case 1: object->unk94 &= ~2; break;\n                case 2: object->unk94 &= ~0x20; break;\n                case 3: object->unk94 &= ~0x22; break;\n            }\n            break;\n    }\n    if (animation != -1) {\n        func_15083568((u8 *)object, animation, 0.0f, 0);\n    }\n}'
"""Fresh actual compiler stages for both owners; complete table ownership audit."""
from pathlib import Path
import hashlib,json,re,shlex,struct,subprocess,sys

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_15083384';SOURCE='src/game/generated_AEB40.c';CALLER='src/game/generated_20AE20.c'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def compile_unit(label,src,text,full=False):
 p=O/(label+'-source.c')
 if p.exists():assert p.read_text()==text
 else:p.write_text(text)
 build=O/(label+'-make');target=build/(src+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
 (O/(label+'-dry-recipe.txt')).write_text(q.stdout+q.stderr)
 commands=[shlex.split(x) for x in q.stdout.replace('\\\n','').splitlines() if x and not x.startswith('rm ')];assert len(commands) in (3,5),commands
 if len(commands)==5:
  assert commands[0][:2]==['python3','../tools/asm-processor/asm_processor.py'] and commands[1][0]=='../ido/ido5.3_recomp/cc' and '--post-process' in commands[2]
  cc=commands[1];stage_count=3
 else:cc=commands[0];stage_count=1
 assert cc[0]=='../ido/ido5.3_recomp/cc' and commands[-2][1]=='../tools/pad_generated_object.py' and commands[-1][0]=='mips-linux-gnu-as'
 assert all(x in cc for x in ('-O2','-g3','-mips2','-o32'))
 commands=[[p.relative_to(C).as_posix() if x==src else x for x in row] for row in commands]
 # Old reference bodies must never see newly installed target guards.
 if label.startswith('frozen-before'):
  frozen_guards=(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()
  commands=[[frozen_guards if x=='retail_word_patches.us.csv' else x for x in row] for row in commands]
 prefix=Path(os.path.relpath(TOOLROOT,C)).as_posix()
 commands=[[prefix+x[len('../tools'):] if x.startswith('../tools/') else x for x in row] for row in commands]
 (O/(label+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n')
 mk=O/(label+'-actual.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(x if x=='>' else shlex.quote(x) for x in row)+'\n' for row in (commands if full else commands[:stage_count])))
 q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/(label+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 raw=O/(label+'-owner.o');raw.write_bytes(Path(str(target)+'.compact').read_bytes())
 return raw,target

def main():
 assert not(O/'owner-table-audit.json').exists()
 primary='conker/'+SOURCE;caller='conker/'+CALLER
 assert (B/primary).read_bytes()==(O/'before-source.c').read_bytes()
 raw0,pad0=compile_unit('frozen-before',SOURCE,(B/primary).read_text(),True)
 raw1,_=compile_unit('selected',SOURCE,(O/'candidate-01-source.c').read_text())
 assert pad0.read_bytes()==(B/'conker/build/src/game/generated_AEB40.c.o').read_bytes()
 assert same_functions(raw0,O/'before-owner.o',set())==31
 assert normalized_pools(raw0)==normalized_pools(O/'before-owner.o')
 assert same_functions(raw1,O/'candidate-01-owner.o',set())==31
 assert normalized_pools(raw1)==normalized_pools(O/'candidate-01-owner.o')
 assert same_functions(raw0,raw1,{FN})==30
 beforecaller,callerpad=compile_unit('frozen-before-caller',CALLER,(B/caller).read_text(),True)
 selectedcaller,selectedpad=compile_unit('selected-caller',CALLER,(O/'candidate-caller-prototype.c').read_text(),True)
 assert callerpad.read_bytes()==selectedpad.read_bytes()==(B/'conker/build/src/game/generated_20AE20.c.o').read_bytes()
 caller_functions=same_functions(beforecaller,selectedcaller,set());assert normalized_pools(beforecaller)==normalized_pools(selectedcaller)
 old=normalized_pools(raw0);new=normalized_pools(raw1)
 assert old['.data']==new['.data']
 a,ar=old['.rodata'];z,zr=new['.rodata'];assert len(a)==288 and len(z)==400
 assert a[:276]==z[:276] and not any(a[276:]) and not any(z[396:])
 assert tuple(x for x in zr if x[0]<276)==ar
 entries=[x for x in zr if x[0]>=276];assert len(entries)==30
 table=struct.unpack('>30I',(O/'original-jtbl_8009CD54.bin').read_bytes()[:120]);mapped=[]
 for i,(offset,fn,relative) in enumerate(entries):
  assert offset==276+i*4 and fn==FN and relative%4==0
  index=relative//4;original_index=index+(index>=56)
  assert table[i]==0x15083384+4*original_index,(i,relative,hex(table[i]))
  mapped.append(dict(mode=i+9,raw_word=index,retail_word=original_index,retail_target=hex(table[i])))
 syms={n:f[1] for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if n};syms['.rodata']=syms['.rdata']=syms['jtbl_8009CC40_game'];assert syms['.rodata']==0x8009cc40
 data,refs=payload(raw1,FN);raw=tuple(bound_blob(data,refs,syms));truth=struct.unpack('>121I',(O/'original-func_15083384.bin').read_bytes())
 diffs=[dict(raw_index=i,retail_index=i+(i>=56),raw=f'0x{w:08X}',retail=f'0x{truth[i+(i>=56)]:08X}') for i,w in enumerate(raw) if w!=truth[i+(i>=56)]]
 assert [x['raw_index'] for x in diffs]==[5,15,17,21,24,27,33,49,54,55]
 assert raw[54:56]==(0x10000036,0xac8b0094) and truth[54:57]==(0xac8b0094,0x10000037,0x8fb9001c)
 # Find every literal direct JAL and retain original caller provenance, not only
 # the one caller already represented by recovered C.
 contexts=[]
 for asm in sorted((B/'conker/asm').glob('*.s')):
  s=asm.read_text()
  for hit in re.finditer(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/\s+jal\s+func_15083384\b',s):
   before=s[:hit.start()];fn=re.findall(r'glabel (\w+)',before)[-1];lines=s.splitlines();line=s[:hit.start()].count('\n')
   contexts.append(dict(assembly=asm.relative_to(B).as_posix(),function=fn,prepared_offset='0x'+hit[1].lower(),address='0x'+hit[2].lower(),window='\n'.join(lines[max(0,line-10):line+6])))
 assert {int(x['prepared_offset'],16) for x in contexts}=={0xb0514,0x215660},contexts
 report=dict(function=FN,primary_functions=31,primary_raw_neighbors_preserved=30,caller_functions_preserved=caller_functions,caller_raw_pools_preserved=True,caller_padded_whole_object_equal=True,primary_before_padded_equal_live=True,preview_functions_and_pools_reverified=True,raw_words=120,retail_words=121,frame=32,aligned_equal_words=110,remaining_differences=diffs,rodata_before=288,rodata_after=400,prefix_bytes_preserved=276,preceding_table_relocations_preserved=len(ar),old_trailing_zero_bytes_repurposed=12,new_active_table_bytes=120,new_trailing_zero_bytes=4,all30_new_table_targets_equal_under_index_mapping=True,table= mapped,original_callers=contexts,source_SHA256=sha(O/'selected-source.c'),raw_owner_SHA256=sha(raw1),caller_source_SHA256=sha(O/'selected-caller-source.c'),source_installed=False,matching_credit=0)
 (O/'owner-table-audit.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ('remaining_differences','table','original_callers')}),flush=True)
 for row in contexts:print(json.dumps(row),flush=True)
if __name__=='__main__':main()
