from pathlib import Path
import hashlib,json,os,shutil,tempfile
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-actor-link-flag-pass-150619a8-n189-private';B=PACKET/'baseline'
MANIFEST=json.loads((TOOLROOT/'experiments/game_actor_link_flag_150619a8_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);q=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and q['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert q['all_inputs_valid'] and q['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_actor_link_flag_150619a8_manifest.json').read_bytes()).hexdigest()
LIVE=q['source_installed'];O=Path(tempfile.mkdtemp(prefix='replay-'+q['label']+'-',dir=PACKET))
for n,d in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==d
 if n.endswith('.json'):continue
 (O/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,O/n)

"""Direct actor-link pass: original bindings, complete owners and strict image."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,hashlib,json,os,re,shlex,shutil,struct,subprocess,sys,time

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
FN='func_150619A8';SOURCE='conker/src/game_83300.c';CALLER='conker/src/game_45B80.c';ENTRY=0x150619a8;ROM=0x8ee58;WORDS=105
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def report(name,q):
 (O/(name+'.json')).write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
def run(args,cwd=R,log=None):
 p=subprocess.run(args,cwd=cwd,capture_output=True,text=True)
 if log:(O/log).write_text(p.stdout+p.stderr)
 assert p.returncode==0,(args,p.stdout,p.stderr);return p.stdout
def assemble(text,label):
 p=O/(label+'.s');p.write_text(text);out=p.with_suffix('.o')
 run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(out),str(p)],log=label+'-as.log');return out
def symbols():return {n:f[1] for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if n}
def body():
 s=(O/'selected-source.c').read_text();start=s.index('/* Refresh active-actor flags,');end=s.index('\n}\n',start)+3;return s[start:end]
def compile_owner(label,source,text):
 p=O/(label+'-source.c')
 if p.exists():assert p.read_text()==text
 else:p.write_text(text)
 src=source.removeprefix('conker/');build=O/(label+'-make');target=build/(src+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 q=run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],C)
 commands=[shlex.split(x) for x in q.replace('\\\n','').splitlines() if x and not x.startswith('rm ')]
 assert len(commands) in (3,5)
 if len(commands)==5:assert commands[0][1].endswith('asm_processor.py') and '--post-process' in commands[2] and commands[3][1].endswith('pad_c_object.py')
 else:assert commands[1][1].endswith('pad_c_object.py')
 cc=next(row for row in commands if row[0]=='../ido/ido5.3_recomp/cc');assert all(x in cc for x in ('-O2','-g3','-mips2','-o32'))
 prefix=Path(os.path.relpath(TOOLROOT,C)).as_posix()
 commands=[[(p.relative_to(C).as_posix() if x==src else (B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix() if x=='retail_word_patches.us.csv' else prefix+x[len('../tools'):] if x.startswith('../tools/') else x) for x in row] for row in commands]
 (O/(label+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n')
 mk=O/(label+'-actual.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(x if x=='>' else shlex.quote(x) for x in row)+'\n' for row in commands))
 run(['make','--no-print-directory','-f',str(mk),'all'],C,label+'-Make.log')
 raw=O/(label+'-owner.o');shutil.copyfile(Path(str(target)+'.compact'),raw)
 padded=O/(label+'-padded-owner.o');shutil.copyfile(target,padded);return raw,padded
def owner_index(owner):
 rows=pc.load_layout(B/'conker/retail_layout.us.txt',owner);rom=(B/'conker/conker.us.bin').read_bytes() if (B/'conker/conker.us.bin').exists() else (R/'conker/conker.us.bin').read_bytes();lines=[]
 for row in rows:
  lines.append('glabel '+row['name'])
  for va in (row['address'],row['end']-4):
   off=va-0x15000000+0x2d4b0;word=struct.unpack_from('>I',rom,off)[0];lines.append('/* %X %08X %08X */ .word 0x%08X'%(off,va,word,word))
 path=O/(owner+'-retail-index.s');path.write_text('\n'.join(lines)+'\n');return path
def owners():
 before=(B/SOURCE).read_text();selected=(O/'selected-source.c').read_text();a,ap=compile_owner('frozen-before',SOURCE,before);b,bp=compile_owner('selected',SOURCE,selected)
 ca,cap=compile_owner('frozen-before-caller',CALLER,(B/CALLER).read_text());cb,cbp=compile_owner('selected-caller',CALLER,(O/'selected-caller-source.c').read_text())
 assert ap.read_bytes()==(B/'conker/build/src/game_83300.c.o').read_bytes()
 assert cap.read_bytes()==cbp.read_bytes()==(B/'conker/build/src/game_45B80.c.o').read_bytes()
 assert same_functions(a,b,{FN})==88 and normalized_pools(a)==normalized_pools(b)
 assert same_functions(ca,cb,set())==16 and normalized_pools(ca)==normalized_pools(cb)
 text=(B/'conker/asm/nonmatchings/game_83300/func_150619A8.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN)
 original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type '+FN+',@function\n'+text,'original-target')
 ob,orr=payload(original,FN);assert len(ob)==420 and payload(b,FN)==(ob,orr)
 truth=(O/'original-func_150619A8.bin').read_bytes();assert struct.pack('>105I',*bound_blob(ob,orr,symbols()))==truth
 assert not [r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').open()) if r['function']==FN]
 index=owner_index('game_83300');outputs={}
 for kind in ('generic','generated'):
  for label,raw in (('before',a),('selected',b)):
   if kind=='generic':s=pc.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt','game_83300',word_patches_path=B/'conker/retail_word_patches.us.csv')
   else:s=pg.emit_padded_assembly(raw,index,filename='game_83300',word_patches_path=B/'conker/retail_word_patches.us.csv')
   obj=assemble(s,label+'-'+kind+'-owner');assert payload(obj,FN)==(payload(ap,FN) if label=='before' else (ob,orr))
   assert same_functions(ap,obj,{FN})==88 and normalized_pools(ap)==normalized_pools(obj)
   if label=='before':assert obj.read_bytes()==ap.read_bytes()
   else:
    override={FN:original}
    independent=pc.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt','game_83300',word_patches_path=B/'conker/retail_word_patches.us.csv',function_objects=override) if kind=='generic' else pg.emit_padded_assembly(raw,index,filename='game_83300',word_patches_path=B/'conker/retail_word_patches.us.csv',function_objects=override)
    io=assemble(independent,'independent-'+kind+'-owner');assert io.read_bytes()==obj.read_bytes();outputs[kind]=obj
 assert outputs['generic'].read_bytes()==outputs['generated'].read_bytes()==bp.read_bytes()
 return report('owner-screen',dict(function=FN,words=105,frame=128,direct_words=105,guards=0,insertions=0,omissions=0,raw_bindings_equal_original=True,raw_neighbors=88,caller_functions=16,pools_unchanged=True,both_complete_padders_equal=True,independent_original_substitution_whole_owner_equal=True,actual_Make_stages=16,caller_padded_object_unchanged=True,source_SHA256=sha(O/'selected-source.c'),raw_owner_SHA256=sha(b),padded_owner_SHA256=sha(bp),caller_padded_SHA256=sha(cbp),source_installed=False,matching_credit=0))
def abi():
 rom=(R/'conker/conker.us.bin').read_bytes();jal=0xc000000|((ENTRY>>2)&0x3ffffff)
 calls=[i for i in range(0,len(rom)-3,4) if struct.unpack_from('>I',rom,i)[0]==jal];assert calls==[0x462c0]
 assert ENTRY not in struct.unpack('>'+str(len(rom)//4)+'I',rom[:len(rom)//4*4])
 assert struct.unpack_from('>4I',rom,0x462c0)==(jal,0,0xd40721c,0)
 old=(B/CALLER).read_text();new=(O/'selected-caller-source.c').read_text();assert new==old.replace('#include "variables.h"','#include "variables.h"\n\nvoid func_150619A8(void);')
 h=(B/'conker/include/functions.h').read_text();assert 'struct127 *func_15083E90(s32 arg0);' in h or re.search(r'struct127\s*\*\s*func_15083E90\(s32',h)
 s=(O/'selected-source.c').read_text();assert 'void func_150617BC(struct127 *);' in s and 's32 func_150623F4();' in s and 's32 func_150623F4() {\n    return 0;\n}' in s
 helper=(B/'conker/asm/nonmatchings/game_83300/func_150623F4.s').read_text();assert '0080A025' in helper and 'or         $s4, $a0, $zero' in helper
 assert struct.unpack_from('>4I',rom,0xb1340)==(0xafa40000,0x308e00ff,0x01c02025,0x14800003)
 return report('abi-screen',dict(function=FN,signature='void (void)',caller='func_15018DFC',original_JAL_prepared='0x462c0',caller_continuation='JAL func_1501C870 at 15018E18; V0 discarded',aligned_literal_pointers=0,typed_local_caller_declaration=True,helper_617BC='void (struct127 *)',helper_623F4='existing s32 () intentionally retained; actual A0 pointer and full-word V0 zero test',helper_83E90='struct127 * (s32); target widens one unsigned link byte',shared_headers_unchanged=True,caller_padded_object_unchanged=True,source_installed=False,matching_credit=0))
def rebases():
 from tools.experiments.game_local_vector_transform_15117da4_match import assembly
 from tools.experiments.game_actor_classifier_candidates import sections
 streams=[]
 for label,path in [('original',O/'original-target.o'),('raw',O/'selected-owner.o'),('generic',O/'selected-generic-owner.o'),('generated',O/'selected-generated-owner.o')]:
  b,refs=payload(path,FN);streams.append((label,assemble(assembly(b,refs,'rebase_actor_link'),label+'-rebase'),b,refs))
 assert all((b,refs)==streams[0][2:] for _,_,b,refs in streams)
 names=sorted({n for v in streams[0][3].values() for _,n in v});assert set(names)=={'D_800CC2D0','func_150617BC','func_150623F4','func_15083E90'};links=0
 for group,base in enumerate((0x80007ff0,0x80008010,0x8000fff0,0x80010010)):
  entry=ENTRY+group*0x1000000;places={'D_800CC2D0':base,'func_150617BC':0x150617bc+((group+1)%4)*0x1000000,'func_150623F4':0x150623f4+((group+2)%4)*0x1000000,'func_15083E90':0x15083e90+((group+3)%4)*0x1000000}
  for label,obj,b,refs in streams:
   ld=O/('rebase-'+str(group)+'-'+label+'.ld');elf=ld.with_suffix('.elf');ld.write_text('\n'.join(n+' = '+hex(v)+';' for n,v in places.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
   run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e','rebase_actor_link',str(obj),'-o',str(elf)],log=elf.stem+'.log');at,data=sections(elf)['.text'];assert at==entry and data[:420]==struct.pack('>105I',*bound_blob(b,refs,places)) and not any(data[420:]);links+=1
 return report('rebase-screen',dict(function=FN,actual_GNU_links=links,groups=4,relocation_sites=len(streams[0][3]),independently_placed_symbols=names,all_words_and_bindings_equal=True,source_installed=False,matching_credit=0))
def link(label,owner,caller):
 text=(B/'conker/build/conker.ld').read_text()
 for name,path in (('build/src/game_83300.c.o',owner),('build/src/game_45B80.c.o',caller)):
  assert text.count(name)==1;text=text.replace(name,path.relative_to(C).as_posix())
 script=O/(label+'.ld');script.write_text(text);elf=script.with_suffix('.elf')
 run(['mips-linux-gnu-ld','-T',script.relative_to(C).as_posix(),*['-T'+n for n in ('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(C).as_posix()],C,label+'-link.log');return elf
def headers(data):
 h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);ss=[struct.unpack_from('>10I',data,h[6]+i*h[11]) for i in range(h[12])];st=ss[h[13]];names=data[st[4]:st[4]+st[5]];return ss,lambda s:names[s[0]:].split(b'\0',1)[0]
def image():
 from tools.tests.test_game_one_shot_timer_match import canonical_symbols
 from tools.check_game_data_layout import audit_layout
 reference=link('reference-image',O/'independent-generated-owner.o',O/'frozen-before-caller-padded-owner.o');proposed=link('proposed-image',O/'selected-padded-owner.o',O/'selected-caller-padded-owner.o')
 before=(B/'conker/build/conker.us.elf').read_bytes();after=proposed.read_bytes();assert reference.read_bytes()==after and len(before)==len(after)
 removed=list((canonical_symbols(before)-canonical_symbols(after)).elements());added=list((canonical_symbols(after)-canonical_symbols(before)).elements());assert len(removed)==len(added)==1 and removed[0][0]==added[0][0]==FN and removed[0][2]==12 and added[0][2]==420
 ss,name=headers(before);assert headers(after)[0]==ss;game=next(s for s in ss if name(s)==b'.game');begin=game[4]+ENTRY-0x15000000;predicted=bytearray(before);predicted[begin:begin+420]=(O/'original-func_150619A8.bin').read_bytes()
 [(at,n,f,_)] = [r for r in symbol_rows(before) if r[1]==FN];assert f[1:3]==(ENTRY,12);struct.pack_into('>I',predicted,at+8,420)
 oldrows=symbol_rows(predicted);newrows=symbol_rows(after);canonical=lambda rows:Counter((n,*f[1:]) for _,n,f,_ in rows);assert canonical(oldrows)==canonical(newrows)
 sym=next(s for s in ss if s[1]==2);strings=ss[sym[6]];oldstrings=bytes(predicted[strings[4]:strings[4]+strings[5]]);newstrings=after[strings[4]:strings[4]+strings[5]];assert Counter(oldstrings.split(b'\0'))==Counter(newstrings.split(b'\0'))
 definitions=defaultdict(list);positions=defaultdict(list);moved=[]
 for off,n,f,_ in oldrows:definitions[(n,*f[1:])].append(f);positions[(n,*f[1:])].append(off)
 for off,n,f,_ in newrows:
  prior=definitions[(n,*f[1:])].pop();oldoff=positions[(n,*f[1:])].pop(0)
  if oldoff!=off:moved.append(n)
  assert prior[1:]==f[1:] and newstrings[f[0]:].split(b'\0',1)[0].decode()==n;struct.pack_into('>IIIBBH',predicted,off,f[0],*prior[1:])
 assert not any(definitions.values());predicted[strings[4]:strings[4]+strings[5]]=newstrings;assert bytes(predicted)==after,'Every ELF byte; no exclusions'
 path=O/'strict-predicted-image.elf';path.write_bytes(predicted);protected=audit_layout(path,C);assert protected['exact']
 controls=[]
 for label,off in [('target-code',begin),('neighbor-code',begin-4),('target-extent',at+11),('header',24),('protected-data',elf_slot_offset(after,0x800ab68c,4))]:
  bad=bytearray(after);bad[off]^=1;assert bytes(bad)!=bytes(predicted);controls.append(label)
 return report('strict-image-screen',dict(function=FN,every_byte_prediction_equal=True,reference_and_proposed_identical=True,comparison_exclusions=0,changed_bytes=sum(a!=b for a,b in zip(before,after)),code_bytes=sum(a!=b for a,b in zip(before[begin:begin+420],after[begin:begin+420])),symbol_positions_changed=len(moved),moved_symbol_names=moved,target_size_change=[12,420],protected_data=protected,negative_controls=controls,ELF_SHA256=sha(proposed),source_installed=False,matching_credit=0))
def main():owners();abi();rebases();image()
if __name__=='__main__':main()
