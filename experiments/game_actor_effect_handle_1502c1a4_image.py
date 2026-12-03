"""Independent relocation placements and strict every-byte whole-image proof."""
from collections import Counter,defaultdict
import csv,hashlib,json,struct
from tools.experiments import game_actor_effect_handle_1502c1a4_compile as q
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_one_shot_timer_match import canonical_symbols
from tools.check_game_data_layout import audit_layout
def rebases():
 rows=[r for r in csv.DictReader((q.O/'proposed-guards.csv').open()) if r['function']==q.FN];streams=[]
 for label,name in (('original','original-target.o'),('normalized','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=q.payload(q.O/name,q.FN)
  if label=='normalized':b,refs=q.normalize(b,refs,rows)
  obj=q.assemble(assembly(b,refs,'rebase_actor_effect_handle'),label+'-rebase');streams.append((label,obj,b,refs))
 assert all((b,refs)==streams[0][2:] for _,_,b,refs in streams)
 names=sorted({n for v in streams[0][3].values() for _,n in v});data=[n for n in names if n.startswith('D_')];helpers=[n for n in names if n.startswith('func_')];assert len(data)==5 and len(helpers)==4;links=0
 for group,base in enumerate((0x80007ff0,0x80008010,0x8000fff0,0x80010010)):
  entry=q.ENTRY+group*0x1000000;places={n:base+i*0x20020 for i,n in enumerate(data)};places.update({n:int(n[5:],16)+((group+i)%4)*0x1000000 for i,n in enumerate(helpers)})
  for label,obj,b,refs in streams:
   ld=q.O/('rebase-'+str(group)+'-'+label+'.ld');elf=ld.with_suffix('.elf');ld.write_text('\n'.join(n+' = '+hex(v)+';' for n,v in places.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
   q.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e','rebase_actor_effect_handle',str(obj),'-o',str(elf)],log=elf.stem+'.log');at,text=sections(elf)['.text'];assert at==entry and text[:476]==struct.pack('>119I',*q.bound_blob(b,refs,places)) and not any(text[476:]);links+=1
 return q.report('rebase-screen',dict(function=q.FN,actual_GNU_links=links,placement_groups=4,relocation_sites=len(streams[0][3]),independently_placed_data_symbols=data,independently_placed_helpers=helpers,all119_words_and_bindings_equal=True,source_installed=False,matching_credit=0))
def link(label,owner,caller):
 text=(q.B/'conker/build/conker.ld').read_text()
 for old,path in (('build/src/game/generated_58F80.c.o',owner),('build/src/game_45B80.c.o',caller)):
  assert text.count(old)==1;text=text.replace(old,path.relative_to(q.C).as_posix())
 script=q.O/(label+'.ld');script.write_text(text);elf=script.with_suffix('.elf')
 q.run(['mips-linux-gnu-ld','-T',script.relative_to(q.C).as_posix(),*['-T'+n for n in ('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(q.C).as_posix()],q.C,label+'-link.log');return elf
def headers(data):
 h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);ss=[struct.unpack_from('>10I',data,h[6]+i*h[11]) for i in range(h[12])];st=ss[h[13]];names=data[st[4]:st[4]+st[5]];return ss,lambda s:names[s[0]:].split(b'\0',1)[0]
def image():
 assert json.loads((q.O/'actual-ABI-screen.json').read_bytes())['actual_Make_stages']==16
 reference=link('reference-image',q.O/'independent-generated-owner.o',q.B/'conker/build/src/game_45B80.c.o');proposed=link('proposed-image',q.O/'actual-selected-padded-owner.o',q.O/'actual-selected-caller-padded-owner.o');before=(q.B/'conker/build/conker.us.elf').read_bytes();after=proposed.read_bytes();assert reference.read_bytes()==after and len(before)==len(after)
 removed=list((canonical_symbols(before)-canonical_symbols(after)).elements());added=list((canonical_symbols(after)-canonical_symbols(before)).elements());assert len(removed)==len(added)==1 and removed[0][0]==added[0][0]==q.FN and removed[0][2]==12 and added[0][2]==476
 ss,name=headers(before);assert headers(after)[0]==ss;game=next(s for s in ss if name(s)==b'.game');begin=game[4]+q.ENTRY-0x15000000;predicted=bytearray(before);predicted[begin:begin+476]=(q.O/'original-func_1502C1A4.bin').read_bytes()
 [(at,n,f,_)] = [r for r in q.symbol_rows(before) if r[1]==q.FN];assert f[1:3]==(q.ENTRY,12);struct.pack_into('>I',predicted,at+8,476)
 oldrows=q.symbol_rows(predicted);newrows=q.symbol_rows(after);canonical=lambda rows:Counter((n,*f[1:]) for _,n,f,_ in rows);assert canonical(oldrows)==canonical(newrows)
 sym=next(s for s in ss if s[1]==2);strings=ss[sym[6]];oldstrings=bytes(predicted[strings[4]:strings[4]+strings[5]]);newstrings=after[strings[4]:strings[4]+strings[5]];assert Counter(oldstrings.split(b'\0'))==Counter(newstrings.split(b'\0'))
 definitions=defaultdict(list);positions=defaultdict(list);moved=[]
 for offset,n,f,_ in oldrows:definitions[(n,*f[1:])].append(f);positions[(n,*f[1:])].append(offset)
 for offset,n,f,_ in newrows:
  prior=definitions[(n,*f[1:])].pop();oldoff=positions[(n,*f[1:])].pop(0)
  if oldoff!=offset:moved.append(n)
  assert prior[1:]==f[1:] and newstrings[f[0]:].split(b'\0',1)[0].decode()==n;struct.pack_into('>IIIBBH',predicted,offset,f[0],*prior[1:])
 assert not any(definitions.values());predicted[strings[4]:strings[4]+strings[5]]=newstrings;assert bytes(predicted)==after,'Every byte, no exclusions'
 path=q.O/'strict-predicted-image.elf';path.write_bytes(predicted);protected=audit_layout(path,q.C);assert protected['exact'];controls=[]
 for label,off in [('target-code',begin),('neighbor-code',begin-4),('target-extent',at+11),('header',24),('protected-data',q.elf_slot_offset(after,0x800ab68c,4))]:
  bad=bytearray(after);bad[off]^=1;assert bytes(bad)!=bytes(predicted);controls.append(label)
 return q.report('strict-image-screen',dict(function=q.FN,every_byte_prediction_equal=True,reference_and_proposed_identical=True,comparison_exclusions=0,changed_bytes=sum(a!=b for a,b in zip(before,after)),code_bytes=sum(a!=b for a,b in zip(before[begin:begin+476],after[begin:begin+476])),symbol_positions_changed=len(moved),moved_symbol_names=moved,target_size_change=[12,476],symbol_and_string_serialization_closed_by_named_definition_multisets=True,protected_data=protected,negative_controls=controls,ELF_SHA256=q.sha(proposed),source_installed=False,matching_credit=0))
def main():rebases();image()
if __name__=='__main__':main()
