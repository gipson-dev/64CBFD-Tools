"""Independent original/C full links and every-byte prediction, no exclusions."""
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,struct,subprocess
from tools.experiments import game_menu_action_dispatch_151e4bd8_compile as r
from tools.tests.test_game_one_shot_timer_match import canonical_symbols,symbol_rows
from tools.experiments.game_actor_classifier_candidates import sections
from tools.check_game_data_layout import audit_layout
def link(label,owner):
 text=(r.B/'conker/build/conker.ld').read_text();old='build/src/game/generated_20AE20.c.o';assert text.count(old)==1;text=text.replace(old,owner.relative_to(r.C).as_posix())
 script=r.O/(label+'.ld');elf=script.with_suffix('.elf');script.write_text(text)
 q=subprocess.run(['mips-linux-gnu-ld','-T',script.relative_to(r.C).as_posix(),*['-T'+n for n in ('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(r.C).as_posix()],cwd=r.C,capture_output=True,text=True);(r.O/(label+'-link.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr;return elf
def headers(data):
 h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);ss=[struct.unpack_from('>10I',data,h[6]+i*h[11]) for i in range(h[12])];st=ss[h[13]];names=data[st[4]:st[4]+st[5]];return ss,lambda s:names[s[0]:].split(b'\0',1)[0]
def main():
 actual=json.loads((r.O/'snapshot-actual-recipe.json').read_bytes());assert actual['total_actual_Make_commands']==3 and actual['comparison_exclusions']==0
 with ThreadPoolExecutor(max_workers=2) as pool:
  jobs=[pool.submit(link,'snapshot-reference-image',r.O/'independent-generated-owner.o'),pool.submit(link,'snapshot-proposed-image',r.O/'actual-selected-padded-owner.o')];reference_path,proposed_path=[j.result() for j in jobs]
 before=(r.B/'conker/build/conker.us.elf').read_bytes();reference=reference_path.read_bytes();after=proposed_path.read_bytes();assert reference==after and len(after)==len(before)
 removed=list((canonical_symbols(before)-canonical_symbols(after)).elements());added=list((canonical_symbols(after)-canonical_symbols(before)).elements());assert len(removed)==len(added)==1 and removed[0][0]==added[0][0]==r.FN and removed[0][2]==12 and added[0][2]==492
 ss,name=headers(before);other,_=headers(after);assert ss==other;game=next(s for s in ss if name(s)==b'.game');assert game[3]==0x15000000;begin=game[4]+0x1e4bd8;end=begin+492
 predicted=bytearray(before);predicted[begin:end]=(r.O/'original-func_151E4BD8.bin').read_bytes();matches=[x for x in symbol_rows(before) if x[1]==r.FN];assert len(matches)==1;at,_,fields,_=matches[0];assert fields[1:3]==(0x151e4bd8,12);struct.pack_into('>I',predicted,at+8,492)
 baseline_rows=symbol_rows(bytes(predicted));reference_rows=symbol_rows(after);canonical=lambda rows:Counter((n,*f[1:]) for _,n,f,_ in rows);assert canonical(baseline_rows)==canonical(reference_rows) and len(baseline_rows)==len(reference_rows)
 sym=next(s for s in ss if s[1]==2);strings=ss[sym[6]];oldstrings=bytes(predicted[strings[4]:strings[4]+strings[5]]);newstrings=after[strings[4]:strings[4]+strings[5]];assert Counter(oldstrings.split(b'\0'))==Counter(newstrings.split(b'\0'))
 definitions=defaultdict(list);positions=defaultdict(list);moved_names=[]
 for old_offset,n,f,_ in baseline_rows:definitions[(n,*f[1:])].append(f);positions[(n,*f[1:])].append(old_offset)
 for offset,n,f,_ in reference_rows:
  prior=definitions[(n,*f[1:])].pop();old_offset=positions[(n,*f[1:])].pop(0)
  if old_offset!=offset:moved_names.append(n)
  assert prior[1:]==f[1:] and newstrings[f[0]:].split(b'\0',1)[0].decode()==n;struct.pack_into('>IIIBBH',predicted,offset,f[0],*prior[1:])
 assert not any(definitions.values());predicted[strings[4]:strings[4]+strings[5]]=newstrings;assert bytes(predicted)==after,'Every ELF byte; no exclusions'
 target=r.O/'snapshot-strict-predicted-image.elf';target.write_bytes(predicted);protected=audit_layout(target,r.C);assert protected['exact']
 changed=[n for n,v in sections(r.B/'conker/build/conker.us.elf').items() if sections(target)[n]!=v];assert set(changed)<={'.game','.symtab','.strtab'}
 from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
 table_spans=[]
 for va,n,path in ((0x800ab68c,200,'original-menu-records.bin'),(0x800ab7bc,24,'original-sequence-records.bin')):
  table_at=elf_slot_offset(after,va,n);assert after[table_at:table_at+n]==(r.O/path).read_bytes()==before[table_at:table_at+n];table_spans.append((table_at,n))
 controls=[]
 for label,offset in (('target-code',begin),('neighbor-code',begin-4),('target-extent',at+11),('unrelated-header',24),('menu-table',table_spans[0][0]),('sequence-table',table_spans[1][0])):
  bad=bytearray(after);bad[offset]^=1;assert bytes(bad)!=bytes(predicted);controls.append(label)
 q=dict(function=r.FN,reference_and_proposed_images_identical=True,every_byte_prediction_equal=True,comparison_exclusions=0,changed_bytes=sum(a!=b for a,b in zip(before,after)),target_code_changed_bytes=sum(a!=b for a,b in zip(before[begin:end],after[begin:end])),metadata_size_change=[12,492],symbol_positions_changed=len(moved_names),moved_symbol_names=moved_names,symtab_changed_bytes=sum(a!=b for a,b in zip(before[sym[4]:sym[4]+sym[5]],after[sym[4]:sym[4]+sym[5]])),strtab_changed_bytes=sum(a!=b for a,b in zip(oldstrings,newstrings)),symbol_and_string_permutations_closed_by_named_definition_multisets=True,changed_sections=changed,all_other_named_symbols_equal=True,section_headers_identical=True,runtime_tables_preserved_bytes=224,protected_data=protected,negative_controls=controls,ELF_SHA256=r.sha(proposed_path),predicted_ELF_SHA256=r.sha(target),source_installed=False,matching_credit=0)
 (r.O/'strict-image-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
