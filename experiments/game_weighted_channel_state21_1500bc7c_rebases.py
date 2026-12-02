"""Sixteen real GNU links with independent pointer and callback placements."""
import csv,json,struct,subprocess
from tools.experiments import game_weighted_channel_state21_1500bc7c_compile as r
from tools.experiments.game_weighted_channel_state21_1500bc7c_owner import assemble,normalize
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
def main():
 rows=[x for x in csv.DictReader((r.O/'proposed-guards.csv').open())if x['function']==r.FN];streams=[];name='rebase_weighted_channel_state'
 for label,n in(('original','original-target.o'),('raw-normalized','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(r.O/n,r.FN)
  if label=='raw-normalized':b,refs=normalize(b,refs,rows)
  obj=assemble(assembly(b,refs,name),'snapshot-rebase-'+label);streams.append((label,obj,b,refs))
 assert all((b,refs)==streams[0][2:]for _,_,b,refs in streams);assert {k for _,_,_,refs in streams for v in refs.values()for k,_ in v}=={'R_MIPS_HI16','R_MIPS_LO16','R_MIPS_26'}
 out=r.O/'snapshot-rebases';out.mkdir(exist_ok=True);links=0
 for group,base in enumerate((0x80007ff0,0x80008010,0x8000fff0,0x80010010)):
  entry=0x1500bc7c+group*0x1000000;places={'D_80095C64':base,'D_800DDBD0':base+0x18020,'func_1500AF08':0x1500af08+group*0x1000000};truth=None
  for label,obj,b,refs in streams:
   p=out/(str(group)+'-'+label+'.ld');elf=p.with_suffix('.elf');p.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in places.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
   q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(p),'-e',name,str(obj),'-o',str(elf)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
   at,text=sections(elf)['.text'];words=r.bound_blob(b,refs,places);assert at==entry and text[:452]==struct.pack('>113I',*words)and text[452:]==bytes(len(text)-452)
   if truth is None:truth=words
   else:assert truth==words
   links+=1
 q=dict(function=r.FN,actual_GNU_links=links,placement_groups=4,relocation_sites=len(streams[0][3]),independent_original_raw_normalization_and_two_padders_equal=True,independent_weight_state_and_helper_placements=True,all113_linked_words_equal=True,source_installed=False,matching_credit=0);(r.O/'snapshot-rebase-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
