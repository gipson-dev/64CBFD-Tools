"""Actual GNU links of original, raw and both guarded padded target streams."""

from tools.experiments import game_vertex_color_buffer_150127b0_packet as target_packet
from pathlib import Path
import json,struct,subprocess,sys
from tools.experiments import game_vertex_color_buffer_150127b0_compile as m
from tools.experiments.game_vertex_color_buffer_150127b0_owner import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
O=m.O;R=m.R;FN=m.FN;ENTRY=0x150127b0
def main():
 target_packet.prepare()
 work=O/'replay-rebases';work.mkdir(exist_ok=True);entries=[]
 for label,path in [('original',O/'replay-independent-original-target.o'),('raw',O/'semantic-owner.o'),('generic',O/'replay-proposed-generic.o'),('generated',O/'replay-proposed-generated.o')]:
  blob,refs=m.payload(path,FN);obj=work/(label+'.o');assemble(assembly(blob,refs,FN),obj);entries.append((label,obj,blob,refs))
 names={n for _,_,_,refs in entries for rows in refs.values()for _,n in rows};bases=(0x80007ffc,0x80008000,0x8000fffc,0x80010000);links=0
 for group,base in enumerate(bases):
  syms={n:(int(n[2:],16)+base-0x800be510)&0xffffffff if n.startswith('D_')else dict(allocate_memory=0x10003c40,bzero=0x100226f0).get(n,int(n.rsplit('_',1)[1],16)if n.startswith('func_')else 0)for n in names}
  assert syms['D_800BE520']==syms['D_800BE510']+16
  assert [syms[n]for n in ('D_800B0E44','D_800B0E48','D_800B0E4C')]==[syms['D_800B0E40']+4*i for i in (1,2,3)]
  entry=ENTRY+group*0x1000000;truth=None
  for label,obj,blob,refs in entries:
   ld=work/(str(group)+'-'+label+'.ld');elf=ld.with_suffix('.elf');ld.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in syms.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
   q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e',FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
   address,text=sections(elf)['.text'];expected=struct.pack('>309I',*m.bound_blob(blob,refs,syms));assert address==entry and text[:1236]==expected and text[1236:]==bytes(len(text)-1236)
   if label=='original':truth=text[:1236]
   elif label!='raw':assert text[:1236]==truth
   links+=1
 q=dict(actual_GNU_links=links,entry_delta_groups=[hex(i*0x1000000)for i in range(4)],data_HI16_LO16_seams=[hex(n)for n in bases],original_generic_generated_bound_words_equal=True,raw_GNU_links_equal_independent_binding_prediction=True,required_pool_end_alias=16,required_count_alias_offsets=[4,8,12],source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
