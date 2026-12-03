"""Actual mixed/generated recipes and both complete padding APIs, no new guards."""
from tools.experiments import game_actor_state_update_15052590_match as p
from pathlib import Path
import csv,hashlib,json,shlex,shutil,struct,sys
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
O=p.O;R=p.R;B=p.B;C=p.C;FN=p.FN
def run(args,cwd=C,log=None):
 q=p.subprocess.run([str(a) for a in args],cwd=cwd,capture_output=True,text=True)
 if log:(O/log).write_text(q.stdout+q.stderr)
 assert q.returncode==0,(args,q.stdout[-2000:],q.stderr[-2000:]);return q.stdout
def assemble(text,label):
 src=O/(label+'.s');obj=src.with_suffix('.o');src.write_text(text);run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',obj,src],R,label+'-as.log');return obj
def actual(source,label,selected):
 sourcefile=O/('selected-'+label+'-source.c') if selected else B/source;text=sourcefile.read_text();copy=O/('actual-'+label+('-selected' if selected else '-before')+'-source.c');copy.write_text(text);build=O/('actual-'+label+('-selected' if selected else '-before')+'-make');src=source.removeprefix('conker/');target=build/(src+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 dry=run(['make','--no-print-directory','-f',B/'conker/Makefile','-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()]);commands=[shlex.split(line) for line in dry.replace('\\\n','').splitlines() if line and not line.startswith('rm ')]
 assert len(commands)==(5 if label=='owner' else 3) and all(word in next(c for c in commands if c[0]=='../ido/ido5.3_recomp/cc') for word in ('-O2','-g3','-mips2','-o32'))
 if label=='helper':assert '-Wo,-loopunroll,0' in commands[0]
 if label=='caller':assert '--rodata-symbol' in commands[1] and 'D_800A196C' in commands[1]
 commands=[[(copy.relative_to(C).as_posix() if v==src else (B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix() if v=='retail_word_patches.us.csv' else v) for v in row] for row in commands]
 (O/('actual-'+label+('-selected' if selected else '-before')+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');mk=O/('actual-'+label+('-selected' if selected else '-before')+'.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(v if v=='>' else shlex.quote(v) for v in row)+'\n' for row in commands));run(['make','--no-print-directory','-f',mk,'all'],log=mk.stem+'-Make.log')
 raw=O/('actual-'+label+('-selected' if selected else '-before')+'-raw.o');shutil.copyfile(Path(str(target)+'.compact'),raw);return raw,target,commands
def synthetic(owner):
 rows=pc.load_layout(B/'conker/retail_layout.us.txt',owner);rom=(R/'conker/conker.us.bin').read_bytes();lines=['/* Complete ROM-derived owner inventory, not recovered assembly. */']
 for row in rows:
  lines.append('glabel '+row['name'])
  for va in range(row['address'],row['end'],4):
   at=va-0x15000000+0x2d4b0;word=struct.unpack_from('>I',rom,at)[0];lines.append(f'/* {at:06X} {va:08X} {word:08X} */ .word 0x{word:08X}')
 f=O/(owner+'-layout.s');f.write_text('\n'.join(lines)+'\n');return f
def main():
 records={};guards=B/'conker/retail_word_patches.us.csv';truth=p.payload(O/'original-target.o',FN)
 for label,source,owner,stub in [('owner',p.SRC,'game_77AD0','func_15054F74'),('helper','conker/src/game/generated_49D30.c','generated_49D30','func_1502178C'),('caller','conker/src/game/generated_11FF10.c','generated_11FF10',None)]:
  old,before,bc=actual(source,label,False);new,after,ac=actual(source,label,True);assert before.read_bytes()==(B/('conker/build/'+source.removeprefix('conker/')+'.o')).read_bytes();exclude={FN,stub} if label=='owner' else {stub} if stub else set();fixed=p.same_functions(old,new,exclude);assert (fixed==56 or label=='caller') and p.normalized_pools(old)==p.normalized_pools(new)
  if label=='caller':
   assert before.read_bytes()==after.read_bytes();records[label]=dict(source=source,object='conker/build/'+source.removeprefix('conker/')+'.o',filename=owner,actual_recipe_stages=len(bc)+len(ac),unchanged_functions=fixed,entire_padded_object_identical=True,raw_and_padded_pools_fixed=True,SDK_actor_declaration_repaired=True,selected_source_sha256=p.sha(O/'selected-caller-source.c'),padded_sha256=p.sha(after),raw_sha256=p.sha(new));continue
  if label=='owner':assert p.payload(new,FN)==truth
  oldstub,oldrefs=p.payload(old,stub);newstub,newrefs=p.payload(new,stub);assert not oldrefs and not newrefs and oldstub.hex()=='0000102503e0000800000000';prefix='afa40000' if label=='owner' else 'afa40000afa50004afa60008';assert newstub.hex()==prefix+oldstub.hex()
  inventory=synthetic(owner) if label=='owner' else B/'conker/asm/49D30.s';outputs={}
  for kind,emit in [('generic',lambda obj,override=None:pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',owner,word_patches_path=guards,function_objects=override)),('generated',lambda obj,override=None:pg.emit_padded_assembly(obj,inventory,filename=owner,word_patches_path=guards,function_objects=override))]:
   base=assemble(emit(old),label+'-before-'+kind);assert base.read_bytes()==before.read_bytes();selected=assemble(emit(new),label+'-selected-'+kind);assert selected.read_bytes()==after.read_bytes();assert p.same_functions(base,selected,exclude)==56 and p.normalized_pools(base)==p.normalized_pools(selected);outputs[kind]=selected
   if label=='owner':
    independent=assemble(emit(new,{FN:O/'original-target.o'}),label+'-original-substitution-'+kind);assert independent.read_bytes()==selected.read_bytes()
  assert outputs['generic'].read_bytes()==outputs['generated'].read_bytes()
  records[label]=dict(source=source,object='conker/build/'+source.removeprefix('conker/')+'.o',filename=owner,actual_recipe_stages=len(bc)+len(ac),unchanged_functions=56,raw_and_padded_pools_fixed=True,both_complete_padders_equal=True,typed_placeholder=stub,typed_placeholder_before_words=3,typed_placeholder_after_words=len(newstub)//4,typed_placeholder_only_incoming_home_stores_added=True,typed_placeholder_matching_credit=0,selected_source_sha256=p.sha(O/('selected-'+label+'-source.c')),padded_sha256=p.sha(after),raw_sha256=p.sha(new))
 report=dict(function=FN,words=116,frame=40,guards=0,insertions=0,omissions=0,raw_byte_exact=True,actual_total_recipe_stages=sum(r['actual_recipe_stages'] for r in records.values()),owner_reports=records,original_target_substitution_equal=True,shared_headers_and_Makefile_and_guards_fixed=True,source_installed=False,matching_credit=0)
 (O/'objects.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
