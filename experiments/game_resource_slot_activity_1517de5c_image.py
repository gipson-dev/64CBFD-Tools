"""N193 real raw/normalized links and strict two-function image prediction."""
from collections import Counter,defaultdict
import csv,json,struct,re
from tools.experiments import game_resource_slot_activity_1517de5c_compile as q
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_one_shot_timer_match import canonical_symbols
from tools.check_game_data_layout import audit_layout
from tools.experiments import game_resource_slot_activity_1517de5c_proof as proof
def rebases():
 rows=[r for r in csv.DictReader((q.O/'proposed-guards.csv').open()) if r['function']==q.FN];streams=[]
 for label,name in [('original','original-target.o'),('normalized','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')]:
  data,refs=q.payload(q.O/name,q.FN)
  if label=='normalized':data,refs=q.normalize(data,refs,rows)
  obj=q.assemble(assembly(data,refs,'rebase_resource_activity'),label+'-rebase');streams.append((label,obj,data,refs,0))
 assert all((data,refs)==streams[0][2:4] for _,_,data,refs,_ in streams)
 raw=q.O/'selected-owner.o';data,refs=q.payload(raw,q.FN);offset=next(f[1] for _,n,f,_ in q.symbol_rows(raw.read_bytes()) if n==q.FN)
 streams.append(('raw-real-object',raw,data,refs,offset));syms=q.symbols();links=0;raw_words=[]
 for group,base in enumerate((0x80007f00,0x80007ff0,0x8000ff80,0x80018010)):
  entry=q.ENTRY+group*0x1000000;places=dict(syms)
  parents={'destinations':base,'slots':(0x80107ff0,0x80108000,0x8010fff0,0x80118000)[group]}
  for name,(parent,add) in proof.ALIAS.items():places[name]=parents[parent]+add
  places.update(D_800DDD20=0x80207ffc+group*0x20000,D_800CC2D0=0x80308004+group*0x20000,D_800DBFF0=0x8040fff0+group*0x20000,func_1517BBAC=0x1517bbac+group*0x1000000)
  for label,obj,data,refs,offset in streams:
   ld=q.O/('rebase-'+str(group)+'-'+label+'.ld');elf=ld.with_suffix('.elf')
   # Defined helper is deliberately overridden too; raw object relocation order is retained.
   ld.write_text('\n'.join(n+' = '+hex(v)+';' for n,v in sorted(places.items()) if n!=q.FN and re.fullmatch(r'[A-Za-z_]\w*',n))+'\nSECTIONS { .text '+hex(entry-offset)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.mdebug) *(.data) *(.bss) } }\n')
   q.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e',q.FN if offset else 'rebase_resource_activity',str(obj),'-o',str(elf)],log=elf.stem+'.log')
   at,text=sections(elf)['.text'];assert at+offset==entry;blob=text[offset:offset+512]
   assert blob==struct.pack('>128I',*q.bound_blob(data,refs,places)),(group,label,'GNU carry/pairing differs')
   if label=='raw-real-object':raw_words.append(dict(group=group,entry=entry,places={n:places[n] for n in (*proof.ALIAS,'D_800DDD20','D_800CC2D0','D_800DBFF0','func_1517BBAC')},words=list(struct.unpack('>128I',blob))))
   links+=1
 (q.O/'raw-linked-rebases.json').write_text(json.dumps(raw_words,indent=2)+'\n')
 return q.report('rebase-screen',dict(function=q.FN,actual_GNU_links=links,placement_groups=4,real_raw_compiler_relocation_order_retained=True,field_alias_relationships_fixed=True,independently_placed_parents=['destinations','slots','count','actor','view-pointer','helper'],all128_words_verified=True,source_installed=False,matching_credit=0))
def link(label,owner):
 text=(q.B/'conker/build/conker.ld').read_text();old='build/src/game/generated_1A89B0.c.o';assert text.count(old)==1
 text=text.replace(old,owner.relative_to(q.C).as_posix());script=q.O/(label+'.ld');script.write_text(text);elf=script.with_suffix('.elf')
 q.run(['mips-linux-gnu-ld','-T',script.relative_to(q.C).as_posix(),*['-T'+n for n in ('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(q.C).as_posix()],q.C,label+'-link.log');return elf
def headers(data):
 h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);ss=[struct.unpack_from('>10I',data,h[6]+i*h[11]) for i in range(h[12])];st=ss[h[13]];names=data[st[4]:st[4]+st[5]];return ss,lambda s:names[s[0]:].split(b'\0',1)[0]
def image():
 assert json.loads((q.O/'actual-ABI-screen.json').read_bytes())['actual_Make_stages']==6
 reference=link('reference-image',q.O/'independent-generated-owner.o');proposed=link('proposed-image',q.O/'actual-selected-padded-owner.o')
 before=(q.B/'conker/build/conker.us.elf').read_bytes();after=proposed.read_bytes();assert reference.read_bytes()==after and len(before)==len(after)
 removed=list((canonical_symbols(before)-canonical_symbols(after)).elements());added=list((canonical_symbols(after)-canonical_symbols(before)).elements())
 assert {r[0]:r[2] for r in removed}=={q.FN:12,q.HELPER:12} and {r[0]:r[2] for r in added}=={q.FN:512,q.HELPER:28}
 ss,name=headers(before);assert headers(after)[0]==ss;game=next(s for s in ss if name(s)==b'.game');predicted=bytearray(before);slots=[];metadata=[]
 for fn,entry,size,blob in [(q.FN,q.ENTRY,512,(q.O/'original-func_1517DE5C.bin').read_bytes()),(q.HELPER,0x1517bbac,28,q.payload(q.O/'selected-owner.o',q.HELPER)[0])]:
  begin=game[4]+entry-0x15000000;assert len(blob)==size;predicted[begin:begin+size]=blob
  [(at,n,f,_)]=[r for r in q.symbol_rows(before) if r[1]==fn];assert f[1:3]==(entry,12);struct.pack_into('>I',predicted,at+8,size)
  slots.append((begin,size));metadata.append(at+11)
 oldrows=q.symbol_rows(predicted);newrows=q.symbol_rows(after);canonical=lambda rows:Counter((n,*f[1:]) for _,n,f,_ in rows);assert canonical(oldrows)==canonical(newrows)
 sym=next(s for s in ss if s[1]==2);strings=ss[sym[6]];oldstrings=bytes(predicted[strings[4]:strings[4]+strings[5]]);newstrings=after[strings[4]:strings[4]+strings[5]]
 assert Counter(oldstrings.split(b'\0'))==Counter(newstrings.split(b'\0'));definitions=defaultdict(list);positions=defaultdict(list);moved=[]
 for offset,n,f,_ in oldrows:definitions[(n,*f[1:])].append(f);positions[(n,*f[1:])].append(offset)
 for offset,n,f,_ in newrows:
  prior=definitions[(n,*f[1:])].pop();oldoff=positions[(n,*f[1:])].pop(0)
  if oldoff!=offset:moved.append(n)
  assert prior[1:]==f[1:] and newstrings[f[0]:].split(b'\0',1)[0].decode()==n;struct.pack_into('>IIIBBH',predicted,offset,f[0],*prior[1:])
 assert not any(definitions.values());predicted[strings[4]:strings[4]+strings[5]]=newstrings
 assert bytes(predicted)==after,'Every byte, two explicit changed slots, no exclusions'
 path=q.O/'strict-predicted-image.elf';path.write_bytes(predicted);protected=audit_layout(path,q.C);assert protected['exact'];controls=[]
 for label,off in [('target-code',slots[0][0]),('companion-code',slots[1][0]),('neighbor-code',slots[0][0]-4),('target-extent',metadata[0]),('companion-extent',metadata[1]),('header',24),('protected-data',q.elf_slot_offset(after,0x800ab68c,4))]:
  bad=bytearray(after);bad[off]^=1;assert bytes(bad)!=bytes(predicted);controls.append(label)
 return q.report('strict-image-screen',dict(function=q.FN,every_byte_prediction_equal=True,reference_and_proposed_identical=True,comparison_exclusions=0,changed_bytes=sum(a!=b for a,b in zip(before,after)),code_bytes=sum(sum(a!=b for a,b in zip(before[begin:begin+n],after[begin:begin+n])) for begin,n in slots),symbol_positions_changed=len(moved),moved_symbol_names=moved,target_size_change=[12,512],companion_size_change=[12,28],companion_explicitly_audited_and_uncredited=True,protected_data=protected,negative_controls=controls,ELF_SHA256=q.sha(proposed),source_installed=False,matching_credit=0))
def main():rebases();image()
if __name__=='__main__':main()
