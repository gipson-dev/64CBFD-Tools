"""Qualify full generated-owner padding and guarded source scheduling."""
from tools.experiments import game_composite_record_preset_150f0a24_match as p
import csv,io,json,shlex,shutil,struct,sys
from collections import Counter
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
OWNER='generated_11C2B0';FN=p.FN;O=p.O;B=p.B;R=p.R;C=p.C
def assembly(data,refs):
 text='.set noat\n.set noreorder\n.text\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'
 for i,(w,) in enumerate(struct.iter_unpack('>I',data)):
  for kind,n in refs.get(4*i,[]):text+=f'.reloc ., {kind}, {n}\n'
  text+=f'.word 0x{w:08X}\n'
 return text+'.size '+FN+',.-'+FN+'\n'
def assemble(text,label):
 f=O/(label+'.s');obj=O/(label+'.o');f.write_text(text)
 p.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(f)])
 return obj
def main():
 proof=json.loads((O/'symbolic-controls.json').read_text());assert proof['all_words_executed'] and len(proof['effective_controls'])==8
 shutil.copyfile(O/'candidate07-source.c',O/'selected-source.c');shutil.copyfile(O/'candidate07-owner.o',O/'selected-owner.o')
 raw,refs=p.payload(O/'selected-owner.o',FN);truth,tr=p.payload(O/'original-target.o',FN);assert len(raw)==len(truth)==456
 assert Counter(v for a in refs.values() for v in a)==Counter(v for a in tr.values() for v in a)
 rows=[]
 for at in range(0,456,4):
  if raw[at:at+4]!=truth[at:at+4] or refs.get(at,[])!=tr.get(at,[]):
   spec=lambda x:';'.join(k+':'+n for k,n in x) or '-'
   rows.append([OWNER,FN,hex(at),f'0x{int.from_bytes(raw[at:at+4],"big"):08X}',f'0x{int.from_bytes(truth[at:at+4],"big"):08X}',spec(refs.get(at,[])),spec(tr.get(at,[])),'Normalize composite attachment preset compiler register allocation and independent scheduling','','','false'])
 buf=io.StringIO();csv.writer(buf,lineterminator='\n').writerows(rows);add=buf.getvalue();original=(B/'conker/retail_word_patches.us.csv').read_bytes();assert original.endswith(b'\n')
 guards=O/'selected-guards.csv';guards.write_bytes(original+add.encode());(O/'guard-additions.csv').write_text(add)
 normalized=bytearray(raw);bindings={k:list(v) for k,v in refs.items()}
 for row in rows:
  at=int(row[2],0);assert int.from_bytes(normalized[at:at+4],'big')==int(row[3],0);assert bindings.get(at,[])==pg.parse_relocation_spec(row[5]);normalized[at:at+4]=int(row[4],0).to_bytes(4,'big');v=pg.parse_relocation_spec(row[6])
  if v:bindings[at]=v
  else:bindings.pop(at,None)
 assert (bytes(normalized),bindings)==(truth,tr)
 assemble(assembly(bytes(normalized),bindings),'normalized-target')
 emitters={'generic':lambda obj,g,override=None:pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=g,function_objects=override),'generated':lambda obj,g,override=None:pg.emit_padded_assembly(obj,B/'conker/asm/11C2B0.s',filename=OWNER,word_patches_path=g,function_objects=override)}
 outputs={}
 for kind,emit in emitters.items():
  before=assemble(emit(O/'before-owner.o',B/'conker/retail_word_patches.us.csv'),'before-'+kind);assert before.read_bytes()==(B/'conker/build/src/game/generated_11C2B0.c.o').read_bytes()
  selected=assemble(emit(O/'selected-owner.o',guards),'selected-'+kind);assert p.payload(selected,FN)==(truth,tr) and p.same_functions(before,selected,{FN})==43 and p.normalized_pools(before)==p.normalized_pools(selected);outputs[kind]=selected
  independent=assemble(emit(O/'selected-owner.o',B/'conker/retail_word_patches.us.csv',{FN:O/'original-target.o'}),'independent-'+kind);assert independent.read_bytes()==selected.read_bytes()
 assert outputs['generic'].read_bytes()==outputs['generated'].read_bytes()
 # Execute the complete captured normal generated recipe in fresh Make output paths.
 for phase,source,guard,expected in [('before',B/('conker/'+p.SRC),B/'conker/retail_word_patches.us.csv',B/'conker/build/src/game/generated_11C2B0.c.o'),('selected',O/'selected-source.c',guards,outputs['generated'])]:
  commands=json.loads((O/'before-commands.json').read_text());relative=O.relative_to(C).as_posix();oldsource=relative+'/before-source.c';prefix=relative+'/before-make/';newprefix=relative+'/actual-'+phase+'-make/'
  rowscmd=[]
  for command in commands:
   converted=[]
   for v in command:
    if v==oldsource:v=source.relative_to(C).as_posix()
    elif v=='retail_word_patches.us.csv':v=guard.relative_to(C).as_posix()
    elif v=='asm/11C2B0.s':v=(B/'conker/asm/11C2B0.s').relative_to(C).as_posix()
    elif v.startswith(prefix):v=newprefix+v[len(prefix):]
    converted.append(v)
   rowscmd.append(converted)
  target=C/newprefix/(p.SRC+'.o');target.parent.mkdir(parents=True,exist_ok=True)
  mk=O/('actual-'+phase+'.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(shlex.quote(v) for v in row)+'\n' for row in rowscmd));p.run(['make','--no-print-directory','-f',str(mk),'all'],log='actual-'+phase+'-Make.log')
  assert target.read_bytes()==expected.read_bytes(),phase
  assert p.payload(PathRaw:=type(O)(str(target)+'.compact'),FN)==p.payload(O/('before-owner.o' if phase=='before' else 'selected-owner.o'),FN)
 q=dict(function=FN,words=114,frame=144,guards=len(rows),insertions=0,omissions=0,raw_byte_exact=False,unchanged_neighbors=43,caller_machine_code_fixed=True,raw_and_padded_pools_fixed=True,both_complete_padders_equal=True,original_substitution_literal_equal=True,actual_Make_stages=6,compiler_profile_fixed=True,headers_and_Makefile_fixed=True,selected_source_sha256=p.sha(O/'selected-source.c'),selected_raw_object_sha256=p.sha(O/'selected-owner.o'),selected_padded_sha256=p.sha(outputs['generated']),selected_guards_sha256=p.sha(guards),source_installed=False,matching_credit=0)
 (O/'objects.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
