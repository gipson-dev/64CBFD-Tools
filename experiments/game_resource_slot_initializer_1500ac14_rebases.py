"""Actual GNU links under independent binding seams, plus fail-closed guards."""
from pathlib import Path
from tools.experiments import game_resource_slot_initializer_1500ac14_packet as target_packet
import csv,io,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_resource_slot_initializer_1500ac14_objects as objects, game_resource_slot_initializer_1500ac14_match as guard_padder
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
def text_section(data):
 h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);hs=[struct.unpack_from('>10I',data,h[6]+i*h[11])for i in range(h[12])];s=hs[h[13]];names=data[s[4]:s[4]+s[5]]
 return hs,names
def main():
 target_packet.prepare()
 where=O/'rebases';where.mkdir(exist_ok=True);routes=[]
 for label,path in(('retail','original-function.o'),('raw','selected-owner.o'),('generic','pad-screen/selected-generic.o'),('generated','pad-screen/selected-generated.o')):
  raw,refs=objects.payload(O/path,objects.FN);obj=where/(label+'.o')
  guard_padder.assemble((O/'original-function.s').read_text()if label=='retail'else assembly(raw,refs,objects.FN),obj);routes.append((label,obj,raw,refs))
 names=sorted(objects.SYMS);links=0
 for group in range(4):
  entry=objects.ENTRY+group*0x1000000;symbols={n:(0x16010000+group*0x1000000+i*0x10000+(0,0x7ffc,0x8000,0xfffc)[(i+group)%4])if n.startswith('func_')else(0x80020000+group*0x1000000+i*0x20000+(0,0x7ffc,0x8000,0xfffc)[(i+group)%4])for i,n in enumerate(names)}
  wanted=bound_blob(routes[0][2],routes[0][3],symbols)
  for label,obj,raw,refs in routes:
   script=where/(str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf');script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n'%entry)
   q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',objects.FN,*['--defsym='+n+'='+hex(v)for n,v in symbols.items()],str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
   linked=sections(elf)['.text'];actual=list(struct.unpack('>92I',linked[1]));assert linked[0]==entry
   assert actual==bound_blob(raw,refs,symbols)
   if label!='raw':assert actual==wanted
   links+=1
 guards=list(csv.DictReader((O/'selected-guards.csv').open(newline='')));row=next(r for r in guards if r['function']==objects.FN);index=int(row['offset'],16)
 raw=bytearray((O/'selected-owner.o').read_bytes());hs,namestring=text_section(raw);text=next(h for h in hs if namestring[h[0]:].split(b'\0',1)[0]==b'.text');value=guard_padder.pg.parse_object(O/'selected-owner.o')[1][objects.FN]['value'];at=text[4]+value+index;struct.pack_into('>I',raw,at,struct.unpack_from('>I',raw,at)[0]^(1<<16));bad=where/'wrong-expected-word.o';bad.write_bytes(raw)
 tests={}
 for kind in('generic','generated'):
  try:
   if kind=='generic':guard_padder.pc.emit_padded_assembly(bad,B/'conker/retail_layout.us.txt','game_36680',word_patches_path=O/'selected-guards.csv')
   else:guard_padder.pg.emit_padded_assembly(bad,O/'owner-layout-witness.s',filename='game_36680',word_patches_path=O/'selected-guards.csv')
  except ValueError as e:assert'patch'in str(e).lower();tests[kind+'-wrong-expected-word']=str(e)
  else:raise AssertionError('Corrupted raw word passed its expected-word guard')
 # Keep the raw word exact but bind its guarded HI16 to a different real
 # global symbol. This must fail specifically at the relocation check.
 raw=bytearray((O/'selected-owner.o').read_bytes());hs,namestring=text_section(raw);symtab=next(h for h in hs if h[1]==2);strings=hs[symtab[6]];table=raw[strings[4]:strings[4]+strings[5]];symbols={}
 for i in range(symtab[5]//16):
  name=struct.unpack_from('>I',raw,symtab[4]+i*16)[0];symbols[bytes(table[name:]).split(b'\0',1)[0].decode()]=i
 rel=next(h for h in hs if namestring[h[0]:].split(b'\0',1)[0]==b'.rel.text');changed=False
 for at in range(rel[4],rel[4]+rel[5],8):
  offset,info=struct.unpack_from('>II',raw,at)
  if offset==value+index:struct.pack_into('>I',raw,at+4,(symbols['D_800DDA90']<<8)|(info&255));changed=True;break
 assert changed;bad=where/'wrong-expected-binding.o';bad.write_bytes(raw)
 for kind in('generic','generated'):
  try:
   if kind=='generic':guard_padder.pc.emit_padded_assembly(bad,B/'conker/retail_layout.us.txt','game_36680',word_patches_path=O/'selected-guards.csv')
   else:guard_padder.pg.emit_padded_assembly(bad,O/'owner-layout-witness.s',filename='game_36680',word_patches_path=O/'selected-guards.csv')
  except ValueError as e:assert'reloc'in str(e).lower();tests[kind+'-wrong-expected-binding']=str(e)
  else:raise AssertionError('Corrupted raw binding passed its relocation guard')
 q=dict(actual_GNU_links=links,independent_rebase_groups=4,signed_HI16_LO16_seams=True,independent_globals_and_provider_targets=True,all92_normalized_words_and11_bindings_exact=True,raw_GNU_links_equal_independent_binding_model=True,fail_closed_controls=tests,source_installed=target_packet.installed(),matching_credit=0)
 (O/'rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
