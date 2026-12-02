"""Sixteen GNU links with measured actor-table alias offsets in four placements."""
import csv,io,json,struct,subprocess
from tools.experiments import game_actor_slot_link_clearer_15060d54_compile as r
from tools.experiments import game_actor_slot_link_clearer_15060d54_packet as target_packet
from tools.experiments.game_actor_slot_link_clearer_15060d54_owner import assemble
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
def decode(s):return[]if s in('','-')else[tuple(x.split(':',1))for x in s.split(';')]
def normalize(data,refs):
 rows={int(x['offset'],0):x for x in csv.DictReader(io.StringIO((r.O/'replay-proposed-guards.csv').read_text()))if x['function']==r.FN};assert len(rows)==31
 out=bytearray();bindings={}
 def emit(w,rr):
  at=len(out);out.extend(struct.pack('>I',w))
  if rr:bindings[at]=rr
 for off in range(0,len(data),4):
  w=struct.unpack_from('>I',data,off)[0];rr=refs.get(off,[]);row=rows.get(off)
  if row:
   assert w==int(row['expected'],0)and rr==decode(row['expected_relocations']);emit(int(row['replacement'],0),decode(row['replacement_relocations']))
   if row['insert_after']:emit(int(row['insert_after'],0),decode(row['insert_after_relocations']))
  else:emit(w,rr)
 assert len(out)==468;return bytes(out),bindings
def validate_aliases(p):
 b=p['D_800CC2D0'];assert p['D_800CC335']==b+101 and p['D_800CC5FC']==b+812 and p['D_800D121C']==b+25*812
def main():
 target_packet.prepare()
 streams=[];name='rebased_actor_link_clearer'
 for label,path in(('original','replay-original-target.o'),('raw-normalized','selected-owner.o'),('normal-padded','replay-selected-generic-owner.o'),('actual-Make','replay-actual-proposed-owner.o')):
  data,refs=r.payload(r.O/path,r.FN)
  if label=='raw-normalized':data,refs=normalize(data,refs)
  obj=assemble(assembly(data,refs,name),'snapshot-rebase-'+label);streams.append((label,obj,data,refs))
 assert all((b,rr)==streams[0][2:]for _,_,b,rr in streams)
 assert{kind for _,_,_,rr in streams for rows in rr.values()for kind,_ in rows}=={'R_MIPS_HI16','R_MIPS_LO16'}
 out=r.O/'replay-snapshot-rebases';out.mkdir(exist_ok=True);links=0;groups=[]
 for group,base in enumerate((0x800CC2D0,0x80007FF0,0x80008010,0x8000FFF0)):
  entry=0x15060D54+group*0x1000000;truth=None;places=dict(D_800CC2D0=base,D_800CC335=base+101,D_800CC5FC=base+812,D_800D121C=base+25*812);validate_aliases(places);groups.append(places)
  for label,obj,data,refs in streams:
   script=out/(str(group)+'-'+label+'.ld');elf=script.with_suffix('.elf');script.write_text('\n'.join(n+' = '+hex(v)+';'for n,v in places.items())+'\nSECTIONS { .text '+hex(entry)+' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n')
   q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(script),'-e',name,str(obj),'-o',str(elf)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
   at,text=sections(elf)['.text'];words=r.bound_blob(data,refs,places);assert at==entry and text[:468]==struct.pack('>117I',*words)and text[468:]==bytes(len(text)-468)
   if truth is None:truth=words
   else:assert words==truth
   links+=1
 bad=dict(groups[0]);bad['D_800D121C']+=812
 try:validate_aliases(bad)
 except AssertionError:pass
 else:raise AssertionError('Counterfeit table extent accepted')
 q=dict(actual_GNU_links=links,placement_groups=4,relocation_sites=len(streams[0][3]),all117_linked_words_equal=True,independent_original_raw_derivation_normal_padder_and_actual_Make_equal=True,HI16_LO16_carries_qualified=True,measured_table_alias_offsets_preserved=True,counterfeit_table_extent_rejected=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-snapshot-rebase-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
