"""Sixteen real GNU links across carry boundaries with all global alias offsets kept."""
import csv,io,json,struct,subprocess
from tools.experiments import game_record_resource_activation_15113c88_compile as r
from tools.experiments import game_record_resource_activation_15113c88_packet as target_packet
from tools.experiments.game_record_resource_activation_15113c88_owner import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
def normalize(data,refs):
 rows={int(x['offset'],0):x for x in csv.DictReader(io.StringIO((r.O/'replay-proposed-guards.csv').read_text()))if x['function']==r.FN};assert len(rows)==19
 decode=lambda s:[]if s in('','-')else[tuple(x.split(':',1))for x in s.split(';')];out=bytearray();bound={}
 for off in range(0,len(data),4):
  word=struct.unpack_from('>I',data,off)[0];rr=refs.get(off,[]);row=rows.get(off)
  if row:
   assert word==int(row['expected'],0)and rr==decode(row['expected_relocations'])
   if row['omit']=='true':continue
   word=int(row['replacement'],0);rr=decode(row['replacement_relocations']);assert not row['insert_after']
  at=len(out);out.extend(struct.pack('>I',word))
  if rr:bound[at]=rr
 assert len(out)==460;return bytes(out),bound
def main():
 target_packet.prepare()
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};streams=[];name='rebase_record_resource_activation'
 for label,path in(('original',r.O/'replay-original-target.o'),('raw-normalized',r.O/'selected-owner.o'),('generic',r.O/'replay-selected-generic-owner.o'),('generated',r.O/'replay-selected-generated-owner.o')):
  data,refs=r.payload(path,r.FN)
  if label=='raw-normalized':data,refs=normalize(data,refs)
  obj=assemble(assembly(data,refs,name),'snapshot-rebase-'+label);streams.append((label,obj,data,refs))
 assert all((data,refs)==streams[0][2:]for _,_,data,refs in streams);assert {k for _,_,_,refs in streams for rows in refs.values()for k,_ in rows}=={'R_MIPS_HI16','R_MIPS_LO16','R_MIPS_26'}
 out=r.O/'replay-snapshot-rebases';out.mkdir(exist_ok=True);links=0
 for group,bias in enumerate((0,0x4100,0x8100,0x10010)):
  entry=0x15113C88+group*0x1000000;truth=None
  for label,obj,data,refs in streams:
   names=sorted({n for rows in refs.values()for _,n in rows});places={n:syms[n]+(group*0x10100 if any(k=='R_MIPS_26'and symbol==n for rows in refs.values()for k,symbol in rows)else bias)for n in names}
   assert places['D_800DBEF4']==places['D_800DBEF0']+4 and places['D_800C3658']-places['D_800C35EA']==0x6E
   script=out/(str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf');script.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in places.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
   q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',name,str(obj),'-o',str(elf)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
   at,text=sections(elf)['.text'];words=tuple(r.bound_blob(data,refs,places));assert at==entry and text[:460]==struct.pack('>115I',*words)and text[460:]==bytes(len(text)-460)
   if truth is None:truth=words
   else:assert truth==words
   links+=1
 q=dict(actual_GNU_links=links,placement_groups=4,relocation_sites=len(streams[0][3]),HI16_LO16_relocations=sum(k in('R_MIPS_HI16','R_MIPS_LO16')for rows in streams[0][3].values()for k,_ in rows),independent_original_checked_raw_derivation_and_both_padders_equal=True,all115_linked_words_equal=True,HI16_LO16_carry_boundaries_checked=True,count_table_pointer_alias_delta_preserved=4,session_flag_alias_delta_preserved=110,alignment_words_credited=0,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-snapshot-rebase-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
