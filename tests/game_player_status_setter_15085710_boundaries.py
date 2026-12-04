"""Fail-closed word, binding, shared-pool, literal image and GNU carry controls."""
import csv,io,json,struct
from tools.experiments import game_player_status_setter_15085710_match as p
from tools.experiments import game_player_status_setter_15085710_objects as q
from tools.tests import game_player_status_setter_15085710_guest as g
from tools.experiments.game_actor_classifier_candidates import sections
from tools.pad_generated_object import ELF_HEADER,SECTION_HEADER,read_c_string

def assembly(blob,refs,fn):
 lines=['.include "macro.inc"','.set noat','.set noreorder','.set gp=64','.text','glabel '+fn]
 for i,(word,) in enumerate(struct.iter_unpack('>I',blob)):
  lines.append('.word 0x%08X'%word)
  for kind,name in refs.get(4*i,[]):lines.append('.reloc .-4,'+kind+','+name)
 lines.append('.size '+fn+',.-'+fn);return '\n'.join(lines)+'\n'
def offsets(obj):
 data=obj.read_bytes();h=ELF_HEADER.unpack_from(data);hs=[SECTION_HEADER.unpack_from(data,h[6]+i*h[11]) for i in range(h[12])];s=hs[h[13]];names=data[s[4]:s[4]+s[5]]
 return {read_c_string(names,v[0]):v[4] for v in hs}
def gnu(blob,refs,fn,s,entry,label):
 obj=q.assemble(assembly(blob,refs,fn),label);ld=p.O/(label+'.ld');elf=ld.with_suffix('.elf');ld.write_bytes(('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%entry).encode())
 r=p.subprocess.run(['mips-linux-gnu-ld','-T',str(ld),'-e',fn,*['--defsym='+n+'='+hex(v) for n,v in s.items() if n!='.rodata'],'-o',str(elf),str(obj)],cwd=p.R,capture_output=True,text=True);assert r.returncode==0,r.stderr[-1500:]
 text=sections(elf)['.text'][1];assert not any(text[len(blob):]);return q.words(text[:len(blob)])
def main():
 raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);q.prove(raw,refs,truth,tr)
 inherited=q.BASE_GUARDS.read_bytes();current=q.GUARDS.read_bytes();assert current.startswith(inherited)
 reader=csv.DictReader(io.StringIO(current.decode()));fields=reader.fieldnames;ours=[r for r in reader if r['function']==p.FN];guarded={int(r['offset'],0) for r in ours}
 assert len(ours)==6 and guarded=={28,36,264,560,592,596} and sum(bool(r['insert_after']) for r in ours)==1 and all(r['omit']=='false' for r in ours)
 layout=p.O/'scoped-layout.csv';lines=(p.B/'conker/retail_layout.us.txt').read_text().splitlines();row=next(line for line in lines[1:] if line.split(',')[1:3]==[q.OWNER,p.FN]);layout.write_bytes((lines[0]+'\n'+row+'\n').encode())
 ledger=p.O/'scoped-guards.csv';s=io.StringIO(newline='');writer=csv.DictWriter(s,fields,lineterminator='\n');writer.writeheader();writer.writerows(ours);ledger.write_bytes(s.getvalue().encode())
 emitters=[lambda obj:q.pc.emit_padded_assembly(obj,layout,q.OWNER,word_patches_path=ledger,rodata_symbol='jtbl_8009D970'),lambda obj:q.pg.emit_padded_assembly(obj,p.O/'original-target.s',filename=q.OWNER,word_patches_path=ledger,rodata_symbol='jtbl_8009D970')]
 rejected=visible=relation_controls=0
 for at in range(0,len(raw),4):
  changed=bytearray(raw);w=struct.unpack_from('>I',changed,at)[0];struct.pack_into('>I',changed,at,w^4);obj=q.assemble(assembly(changed,refs,p.FN),'word-control-'+str(at))
  try:q.prove(changed,refs,truth,tr)
  except AssertionError:relation_controls+=1
  else:raise AssertionError(('Altered relation accepted',at))
  for i,emit in enumerate(emitters):
   if at in guarded:
    try:emit(obj)
    except ValueError:rejected+=1
    else:raise AssertionError(('Altered preimage accepted',at,i))
   else:
    normalized=q.assemble(emit(obj),'word-visible-'+str(at)+'-'+str(i));assert p.payload(normalized,p.FN)!=(truth,tr);visible+=1
 binding_visible=binding_relation=0
 for at in refs:
  changed={k:list(v) for k,v in refs.items()};kind,name=changed[at][0];changed[at]=[(kind,name+'_wrong')];obj=q.assemble(assembly(raw,changed,p.FN),'binding-control-'+str(at))
  try:q.prove(raw,changed,truth,tr)
  except (AssertionError,KeyError):binding_relation+=1
  else:raise AssertionError(('Altered binding relation accepted',at))
  for i,emit in enumerate(emitters):
   normalized=q.assemble(emit(obj),'binding-visible-'+str(at)+'-'+str(i));assert p.payload(normalized,p.FN)!=(truth,tr);binding_visible+=1
 injected=0
 for at in guarded:
  changed=dict(refs);changed[at]=[('R_MIPS_LO16','unexpected_binding')];obj=q.assemble(assembly(raw,changed,p.FN),'injected-binding-'+str(at))
  for emit in emitters:
   try:emit(obj)
   except ValueError:injected+=1
   else:raise AssertionError('Injected guarded binding accepted')
 assert (rejected,visible,relation_controls,injected)==(12,320,166,12)
 original=p.O/'selected-owner.o';data=original.read_bytes();starts=offsets(original);wanted=p.normalized_pools(original);bad=p.O/'bad-pool.o';pool_controls=0
 for at in [starts['.rodata']+i for i in range(80)]+[starts['.rel.rodata']+8*i+7 for i in range(19)]:
  changed=bytearray(data);changed[at]^=1;bad.write_bytes(changed)
  try:observed=p.normalized_pools(bad)
  except (ValueError,AssertionError):pool_controls+=1
  else:assert observed!=wanted;pool_controls+=1
 # Assemble the existing getter independently from the retained original ASM.
 asm=(q.ASM).read_text();start=asm.index('glabel '+q.GETTER);end=asm.index('endlabel '+q.GETTER,start)+len('endlabel '+q.GETTER)
 text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+asm[start:end].replace('endlabel '+q.GETTER,'.size '+q.GETTER+',.-'+q.GETTER)+'\n';original_getter=q.assemble(text,'original-getter')
 links=runs=getter_fixed=0;groups=[]
 for group,(entry,low) in enumerate([(g.ENTRY,None),(0x25085710,0),(0x35085710,0x7ff8),(0x45085710,0x8000),(0x55085710,0xfff8)]):
  s=g.symbols() if low is None else g.symbols(0x81000000+low,0x82000000+low)
  if low is not None:s.update(D_8008FDBC=0x83000000+low,D_800BE616=0x84000000+low,D_800E0C20=0x85000000+low)
  programs=[]
  for i,name in enumerate(('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')):
   blob,binding=p.payload(p.O/name,p.FN);binding={at:[(kind,'jtbl_8009D970' if name=='.rodata' else name) for kind,name in rows] for at,rows in binding.items()};program=gnu(blob,binding,p.FN,s,entry,'gnu-setter-'+str(group)+'-'+str(i));assert program==g.bound(blob,binding,s);programs.append(program);links+=1
  assert programs[0]==programs[2]==programs[3]
  if low is None:assert struct.pack('>167I',*programs[0])==(p.O/'original-target.bin').read_bytes()
  for field,flags,value in __import__('itertools').product(range(12),range(4),(1,0x80000000)):
   c=g.Case(field=field,slot=1,value=value,old=0x7fffffff,mode=flags,gate=flags>>1,second=flags&1)
   machines=[g.verify(w,c,s=s,entry=entry,raw=i==1) for i,w in enumerate(programs)];assert g.state(machines[0])==g.state(machines[2])==g.state(machines[3]);runs+=4
  getters=[]
  for i,obj in enumerate((original_getter,p.O/'before.o',p.O/'selected-owner.o',p.O/'selected-generated.o',p.O/'selected-generic.o')):
   blob,binding=p.payload(obj,q.GETTER);binding={at:[(kind,('jtbl_8009D9A0' if i==1 else 'jtbl_8009D970') if name=='.rodata' else name) for kind,name in rows] for at,rows in binding.items()};getters.append(gnu(blob,binding,q.GETTER,s,entry+668,'gnu-getter-'+str(group)+'-'+str(i)));links+=1
  assert all(w==getters[0] for w in getters);getter_fixed+=5
  groups.append(dict(setter_entry=hex(entry),getter_entry=hex(entry+668),table_base=hex(s['jtbl_8009D970']),getter_table=hex(s['jtbl_8009D9A0']),low16='original' if low is None else hex(low),all_getter_linked_words_fixed=True))
 before=(p.O/'independent-baseline.elf').read_bytes();expected=(p.O/'predicted.elf').read_bytes();assert expected==(p.O/'candidate-link.elf').read_bytes()
 from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
 code=elf_slot_offset(expected,g.ENTRY,668);table=elf_slot_offset(expected,0x8009d970,80);getter=elf_slot_offset(expected,0x150859ac,272);image_controls=0
 from tools.experiments.game_player_status_setter_15085710_image import check_literal_image
 assert check_literal_image(before,expected,(p.O/'original-target.bin').read_bytes())==543
 for at in (0,code,code+667,code+668,table,table+47,table+48,table+79,getter,getter+271,len(expected)-1):
  changed=bytearray(expected);changed[at]^=1
  try:check_literal_image(before,changed,(p.O/'original-target.bin').read_bytes())
  except ValueError:image_controls+=1
  else:raise AssertionError(('Literal gate accepted corruption',at))
 out=dict(function=p.FN,source_words=166,retail_words=167,replacement_guards=6,NOP_insertions=1,omissions=0,all166_source_word_controls=relation_controls,guard_preimages_rejected=rejected,unguarded_word_edits_visible=visible,binding_relation_controls=binding_relation,binding_edits_visible=binding_visible,injected_guard_bindings_rejected=injected,shared_pool_byte_and_R32_controls=pool_controls,GNU_links=links,guest_rebase_executions=runs,independent_original_getter_rebases=getter_fixed,strict_image_controls=image_controls,shared_setter_getter_table_distance_always48=True,all_getter_linked_words_fixed=True,carry_groups=groups,source_installed=False,matching_credit=0)
 (p.O/'boundaries.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
