"""Sixteen actual GNU links with every data binding placed independently."""
import csv,json,struct,subprocess
from tools.experiments import game_menu_action_dispatch_151e4bd8_compile as r
from tools.experiments import game_menu_action_dispatch_151e4bd8_block as proof
from tools.experiments.game_menu_action_dispatch_151e4bd8_owner import assemble,normalize
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
def main():
 rows=[x for x in csv.DictReader((r.O/'proposed-guards.csv').open()) if x['function']==r.FN];streams=[];name='rebase_menu_action'
 for label,n in (('original','original-target.o'),('raw-normalized','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(r.O/n,r.FN)
  if label=='raw-normalized':b,refs=normalize(b,refs,rows)
  obj=assemble(assembly(b,refs,name),'snapshot-rebase-'+label);streams.append((label,obj,b,refs))
 assert all((b,refs)==streams[0][2:] for _,_,b,refs in streams)
 data_names=sorted({n for _,_,_,refs in streams for v in refs.values() for _,n in v if not n.startswith('func_')});out=r.O/'snapshot-rebases';out.mkdir(exist_ok=True);links=0;proofs=[]
 rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(r.O/'original-target.o',r.FN)
 for group,base in enumerate((0x80007ff0,0x80008010,0x8000fff0,0x80010010)):
  entry=0x151e4bd8+group*0x1000000;places={n:base+i*0x20020 for i,n in enumerate(data_names)};places.update(func_1501C730=0x1501c730+group*0x1000000,func_151E557C=0x151e557c+((group+1)%4)*0x1000000);truth=None
  for label,obj,b,refs in streams:
   p=out/(str(group)+'-'+label+'.ld');elf=p.with_suffix('.elf');p.write_text('\n'.join(n+' = '+hex(v)+';' for n,v in places.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
   q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(p),'-e',name,str(obj),'-o',str(elf)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
   at,text=sections(elf)['.text'];words=r.bound_blob(b,refs,places);assert at==entry and text[:492]==struct.pack('>123I',*words) and text[492:]==bytes(len(text)-492)
   if truth is None:truth=words
   else:assert truth==words
   links+=1
  proofs.append(proof.compare(tuple(r.bound_blob(rb,rr,places)),tuple(r.bound_blob(ob,orr,places)),places,False))
 q=dict(function=r.FN,actual_GNU_links=links,placement_groups=4,relocation_sites=len(streams[0][3]),independently_placed_data_symbols=len(data_names),independent_original_raw_normalization_and_two_padders_equal=True,all123_linked_words_equal=True,additional_symbolic_rebase_executions=sum(x['symbolic_executions'] for x in proofs),source_installed=False,matching_credit=0);(r.O/'snapshot-rebase-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
