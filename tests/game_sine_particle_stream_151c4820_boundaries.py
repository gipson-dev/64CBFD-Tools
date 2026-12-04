"""Complete padder mutations, guarded preimages, actual rebases and image rejects."""
import csv,io,json,struct,uuid
from unittest.mock import patch
from tools.experiments import game_sine_particle_stream_151c4820_match as p
from tools.experiments import game_sine_particle_stream_151c4820_owner as q
from tools.experiments import game_sine_particle_stream_151c4820_metadata as metadata
from tools.experiments import game_sine_particle_stream_151c4820_literal_image as image
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_actor_state_tick_integration import same_functions,elf_slot_offset,symbol_rows
from tools.experiments.game_player_status_accessor_match import alloc_pools
PREFIX='boundary-'+uuid.uuid4().hex[:8]
def checked(raw,refs):
 if(raw,refs)!=p.payload(p.O/'original-target.o',p.FN):raise ValueError('Original stream words/bindings changed')
def normalized_mutation(raw,refs):
 rows=json.loads((p.O/'selected-guard-rows.json').read_bytes());data=bytearray();bindings={}
 for at in range(0,len(raw),4):
  row=next((r for r in rows if int(r['offset'],0)==at),None);word=struct.unpack_from('>I',raw,at)[0]
  if row:
   if word!=int(row['expected'],0)or refs.get(at):raise ValueError('Guard preimage changed')
   word=int(row['replacement'],0)
  if refs.get(at):bindings[len(data)]=refs[at]
  data+=struct.pack('>I',word)
  if row and row['insert_after']:data+=struct.pack('>I',int(row['insert_after'],0))
 return bytes(data),bindings
def object_for(raw,refs,label):
 path=p.O/(label+'.o')
 if path.exists():assert p.payload(path,p.FN)==(raw,refs);return path
 return q.function_object(raw,refs,label)
def padded(kind,obj,label):
 path=p.O/(label+'.o')
 if path.exists():return path
 return q.assemble(q.emit(kind,p.O/'before.o',{p.FN:obj}),label)
def linked(obj,entry,symbols,label):
 script=p.O/(PREFIX+'-'+label+'.ld');elf=script.with_suffix('.elf');assert not script.exists();script.write_bytes((f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n').encode());args=['mips-linux-gnu-ld','-m','elf32btsmip','-T',str(script),'-e',p.FN,*[f'--defsym={n}=0x{v:X}'for n,v in sorted(symbols.items())],'-o',str(elf),str(obj)];r=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);assert r.returncode==0 and not r.stderr,r.stderr;blob=sections(elf)['.text'][1];assert len(blob)>=656 and not any(blob[656:]);return blob[:656]
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);checked(*normalized_mutation(raw,refs));q.GUARDS=p.O/'selected-guards.csv';baseline=p.O/'screen-before-generated.o';bank=p.O/'padder-controls';bank.mkdir(exist_ok=True);guarded={int(r['offset'],0)for r in json.loads((p.O/'selected-guard-rows.json').read_bytes())};visible=preimages=0;files={};constructing=not(bank/'manifest.json').exists()
 if not constructing:
  manifest=json.loads((bank/'manifest.json').read_bytes())
  for n,d in manifest['files'].items():assert p.sha(bank/n)==d
 def remember(path):files[path.name]=p.sha(path)
 def fixed(path):assert same_functions(baseline,path,{p.FN})==18 and alloc_pools(baseline)==alloc_pools(path)
 for i in range(163):
  bad=bytearray(raw);bad[4*i+3]^=1;obj=object_for(bytes(bad),refs,'padder-controls/word-'+str(i));remember(obj)
  for kind in('generated','generic'):
   if 4*i in guarded:
    try:q.emit(kind,p.O/'before.o',{p.FN:obj})
    except ValueError:preimages+=1
    else:raise AssertionError(('Guard accepted changed word',kind,i))
   else:
    after=padded(kind,obj,'padder-controls/'+kind+'-'+str(i));assert p.payload(after,p.FN)==normalized_mutation(bytes(bad),refs);fixed(after);remember(after);visible+=1
 assert visible==312 and preimages==14
 binding_edits=0
 for i,at in enumerate(refs):
  bad={k:list(v)for k,v in refs.items()};kind,name=bad[at][0];bad[at][0]=(kind,name+'_WRONG');obj=object_for(raw,bad,'padder-controls/binding-'+str(i));remember(obj)
  for mode in('generated','generic'):
   after=padded(mode,obj,'padder-controls/'+mode+'-binding-'+str(i));expected=normalized_mutation(raw,bad);assert p.payload(after,p.FN)==expected;fixed(after);remember(after)
   try:checked(*p.payload(after,p.FN))
   except ValueError:binding_edits+=1
   else:raise AssertionError('Wrong binding accepted')
 assert binding_edits==22
 injected=0
 for at in sorted(guarded):
  bad={k:list(v)for k,v in refs.items()};bad[at]=[('R_MIPS_32','D_800BE9A4')];obj=object_for(raw,bad,'padder-controls/injected-'+hex(at));remember(obj)
  for mode in('generated','generic'):
   try:q.emit(mode,p.O/'before.o',{p.FN:obj})
   except ValueError:injected+=1
   else:raise AssertionError('Guard accepted unexpected binding')
 assert injected==14
 assert len(files)==515
 if constructing:(bank/'manifest.json').write_bytes((json.dumps(dict(files=files,count=len(files),visible_word_witnesses=312,guard_preimage_rejects=14,binding_witnesses=22,injected_binding_rejects=14),indent=2)+'\n').encode())
 else:assert files==manifest['files']
 fresh=0
 for at in(0,20,24,40,48,60,72,100,124,176,236,308,380,400,444,648):
  assert at not in guarded;obj=bank/('word-'+str(at//4)+'.o');expected=normalized_mutation(*p.payload(obj,p.FN))
  for mode in('generated','generic'):
   after=q.assemble(q.emit(mode,p.O/'before.o',{p.FN:obj}),PREFIX+'-fresh-'+mode+'-'+str(at));assert p.payload(after,p.FN)==expected;fresh+=1
 # Corrupt each proposed replacement and the inserted retail NOP independently.
 base_rows=list(csv.DictReader(io.StringIO(q.GUARDS.read_text())));mine=[i for i,r in enumerate(base_rows)if r['function']==p.FN];assert len(mine)==7;replacement_rejects=0;old=q.GUARDS
 for number in range(8):
  rows=[dict(r)for r in base_rows]
  if number<7:row=rows[mine[number]];row['replacement']=hex(int(row['replacement'],0)^1)
  else:rows[mine[-1]]['insert_after']='0x00000001'
  stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n');writer.writeheader();writer.writerows(rows);path=p.O/(PREFIX+'-bad-guard-'+str(number)+'.csv');path.write_bytes(stream.getvalue().encode());q.GUARDS=path
  for mode in('generated','generic'):
   after=q.assemble(q.emit(mode,p.O/'selected-owner.o'),PREFIX+'-bad-'+str(number)+'-'+mode)
   try:checked(*p.payload(after,p.FN))
   except ValueError:replacement_rejects+=1
   else:raise AssertionError('Changed normalization accepted')
 q.GUARDS=old;assert replacement_rejects==16
 compact=q.function_object(*p.payload(p.O/'screen-selected-generated.o',p.FN),PREFIX+'-normalized-function');symbols={n:int(n.rsplit('_',1)[1],16)if n.startswith(('D_','func_'))else 0x15047d60 for entries in tr.values()for _,n in entries};entry=0x151c4820
 a=linked(p.O/'original-target.o',entry,symbols,'retail-original');b=linked(compact,entry,symbols,'retail-normalized');assert a==b==(p.O/'original-target.bin').read_bytes();variants=1
 for entry in(0x151c4820,0x151c8000,0x151cfffc,0x251c4820,0x851c4820):
  for low in(0,0x7ff8,0x8000,0xfff8):
   bindings={n:((entry&0xf0000000)|(v&0xfffffff))if n.startswith('func_')or n=='sinf'else((v&0xffff0000)+low)&0xffffffff for n,v in symbols.items()};a=linked(p.O/'original-target.o',entry,bindings,'rebase-'+str(variants)+'-original');b=linked(compact,entry,bindings,'rebase-'+str(variants)+'-normalized');assert a==b;variants+=1
 before=(p.B/'conker/build/conker.us.elf').read_bytes();actual=(p.O/'predicted.elf').read_bytes();truth=(p.O/'original-target.bin').read_bytes();image.check(before,actual,truth);h=image.headers(before);named=next(at for at,n,_,_ in symbol_rows(before)if n=='func_15149264');assert h['.game_data'][3]==0x80082b20;image_rejects=0
 for at in(0,elf_slot_offset(before,0x151c4820,656)+8,elf_slot_offset(before,0x151c4510,4),h['.game_data'][4],named+4,h['.strtab'][4]+1):
  bad=bytearray(actual);bad[at]^=1
  try:image.check(before,bytes(bad),truth)
  except ValueError:image_rejects+=1
  else:raise AssertionError('Image corruption accepted')
 original_alloc=metadata.alloc_pools;metadata_rejects=0
 for index,bit in((0,8),(1,0),(2,12),(5,2)):
  def altered(path):
   rows=original_alloc(path)
   if path.name=='selected-owner.o':
    row=rows['.reginfo'];values=list(struct.unpack('>6I',row[4]));values[index]^=1<<bit;rows=dict(rows);rows['.reginfo']=(*row[:4],struct.pack('>6I',*values),row[5])
   return rows
  with patch.object(metadata,'alloc_pools',altered):
   try:metadata.checked()
   except AssertionError:metadata_rejects+=1
   else:raise AssertionError('Metadata corruption accepted')
 assert image_rejects==6 and metadata_rejects==4
 report=dict(function=p.FN,qualified_word_witnesses_verified=312,qualified_witness_objects=515,all18_neighbors_and_metadata_fixed=True,full_word_witnesses_freshly_constructed=constructing,fresh_representative_padder_controls=fresh,guard_word_preimage_rejects=preimages,wrong_binding_witnesses=binding_edits,injected_guard_binding_rejects=injected,replacement_and_inserted_NOP_corruption_rejects=replacement_rejects,actual_GNU_rebase_cases=variants,actual_GNU_links=variants*2,all11_binding_offsets_rebased=True,strict_image_corruption_rejects=image_rejects,raw_metadata_corruption_rejects=metadata_rejects,whole_image_exclusions=0,source_installed=p.SOURCE_INSTALLED,matching_credit=0)
 (p.O/'boundary-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
