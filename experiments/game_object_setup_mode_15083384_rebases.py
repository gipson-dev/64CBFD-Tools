"""Sixteen actual GNU links with independent table/helper carry placements."""
import csv,json,struct,subprocess
from tools.experiments import game_object_setup_mode_15083384_compile as r
from tools.experiments.game_object_setup_mode_15083384_owner import assemble,normalize
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
def main():
 rows=[x for x in csv.DictReader((r.O/'proposed-guards.csv').open()) if x['function']==r.FN];streams=[];name='rebase_setup_mode';cases=struct.unpack('>30I',(r.O/'original-jtbl_8009CD54.bin').read_bytes()[:120])
 for label,n in (('original','original-target.o'),('raw-normalized','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(r.O/n,r.FN)
  if label=='raw-normalized':b,refs=normalize(b,refs,rows)
  refs={off:[(kind,'jtbl_8009CC40_game' if symbol=='.rodata' else symbol) for kind,symbol in v] for off,v in refs.items()}
  obj=assemble(assembly(b,refs,name),'snapshot-rebase-'+label);streams.append((label,obj,b,refs))
 assert all((b,refs)==streams[0][2:] for _,_,b,refs in streams)
 table_asm='.section .rodata,"a"\n.globl jtbl_8009CC40_game\njtbl_8009CC40_game:\n.space 276,0\n'+''.join('.word '+name+'+'+str(x-0x15083384)+'\n' for x in cases)+'.word 0\n'
 table=assemble(table_asm,'snapshot-rebase-table');out=r.O/'snapshot-rebases';out.mkdir(exist_ok=True);links=0
 for group,base in enumerate((0x80007ff0,0x80008010,0x8000fff0,0x80010010)):
  entry=0x15083384+group*0x1000000;helper=0x15083568+((group+1)%4)*0x1000000;places={'jtbl_8009CC40_game':base,'func_15083568':helper};truth=None
  for label,obj,b,refs in streams:
   p=out/(str(group)+'-'+label+'.ld');elf=p.with_suffix('.elf');p.write_text('func_15083568 = '+hex(helper)+';\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } .rodata '+hex(base)+' : SUBALIGN(4) { *(.rodata) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
   q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(p),'-e',name,str(obj),str(table),'-o',str(elf)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
   at,text=sections(elf)['.text'];words=r.bound_blob(b,refs,places);assert at==entry and text[:484]==struct.pack('>121I',*words) and text[484:]==bytes(len(text)-484)
   rt,blob=sections(elf)['.rodata'];assert rt==base and blob==bytes(276)+struct.pack('>30I',*[entry+x-0x15083384 for x in cases])+bytes(4)
   if truth is None:truth=words
   else:assert truth==words
   links+=1
 q=dict(function=r.FN,actual_GNU_links=links,placement_groups=4,code_relocation_sites=3,table_relocation_sites=30,independent_original_raw_normalization_and_two_padders_equal=True,independent_table_and_helper_placements=True,all121_linked_words_equal=True,all30_linked_table_targets_equal=True,source_installed=False,matching_credit=0);(r.O/'snapshot-rebase-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
