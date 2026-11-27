"""Closed fallback CFG, both exact table payloads, complete owner and both padders."""
from pathlib import Path
from tools.experiments import game_eeprom_request_1501c57c_packet as target_packet
import csv,hashlib,io,json,struct,subprocess,sys
from tools.tests import game_eeprom_request_1501c57c_control as control_proof
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import restore_labels,assembly
compile_owner=target_packet.compile_owner
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_actor_transform_position_match import diagnostic_rows
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_action_dispatch_1514d15c_classifier_abi import at
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';FN='func_1501C57C';OWNER='generated_48FD0';ENTRY=0x1501c57c
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,path):
 src=path.with_suffix('.s');src.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I',str(R/'conker/include'),'-o',str(path),str(src)],capture_output=True,text=True);assert q.returncode==0,q.stderr
def symbols(refs):
 result={'.rodata':0x80096964}
 for n in{n for v in refs.values()for _,n in v}:
  if n.startswith(('func_','D_','jtbl_')):result[n]=int(n.split('_',1)[1],16)
  elif n.startswith('.L'):result[n]=int(n[2:].split('_',1)[0],16)
 return result
def canonical(blob,refs):
 words=list(struct.unpack('>106I',blob));out={k:list(v)for k,v in refs.items()};s=symbols(refs)
 for off,rows in refs.items():
  if rows[0][0]=='R_MIPS_PC16':
   assert len(rows)==1;delta=s[rows[0][1]]-(ENTRY+off+4);assert delta%4==0;words[off//4]=(words[off//4]&0xffff0000)|(delta//4&65535);out.pop(off)
 return struct.pack('>106I',*words),out
def qualify_tables(obj):
 pools=normalized_pools(obj);assert pools['.data']is None
 raw,identity=pools['.rodata'];expected=[(i*4,FN,0x88)for i in range(7)]+[(28+4*i,FN,a-ENTRY)for i,a in enumerate((0x1501c678,0x1501c68c,0x1501c6a0,0x1501c6b4,0x1501c6c4,0x1501c6d4,0x1501c6e4))]
 assert len(raw)==64 and raw==bytes(64)and list(identity)==expected,(len(raw),identity)
 elf=(B/'conker/build/conker.us.elf').read_bytes();truth=at(elf,0x80096964,56);assert truth==(R/'conker/conker.us.bin').read_bytes()[0x23b424:0x23b45c]
 prediction=struct.pack('>14I',*[ENTRY+d for _,_,d in identity]);assert prediction==truth
 return dict(tables=2,entries=14,compiler_pool_bytes=64,alignment_bytes=8,all_targets_in_selected_function=True,all_entries_equal_retained_ELF_and_ROM=True,protected_table_sha256=hashlib.sha256(truth).hexdigest())
def main():
 target_packet.prepare()
 full=(B/'conker/asm/48FD0.s').read_text();body=full.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0]
 assemble('.include \"macro.inc\"\n.set noat\n.set noreorder\n.set gp=64\n.text\nglabel '+FN+'\n'+body+'endlabel '+FN+'\n.size '+FN+',.-'+FN+'\n',O/'original-target.o')
 source=target_packet.MANIFEST['selected_source'];assert hashlib.sha256(source.encode()).hexdigest()=='f981b212c2b1ebc800daafc7a22161af22c15dc1b770a3a5ff32cdd4e1b85d45'
 before,bd=compile_owner(R,O,(B/'conker/src/game/generated_48FD0.c').read_text(),'before-owner');obj,ad=compile_owner(R,O,source,'selected-owner');(O/'selected-source.c').write_bytes(source.encode())
 assert same_functions(before,obj,(FN,))==7 and diagnostic_rows(bd)==diagnostic_rows(ad)and not diagnostic_rows(ad)
 assert normalized_pools(before)=={'.rodata':None,'.data':None};table=qualify_tables(obj)
 raw,rr=payload(obj,FN);retail,tr=canonical(*payload(O/'original-target.o',FN));assert len(raw)==len(retail)==424
 s=symbols(tr);s.update(symbols(rr));a=bound_blob(raw,rr,s);b=bound_blob(retail,tr,s);assert struct.pack('>106I',*b)==(R/'conker/conker.us.bin').read_bytes()[0x49a2c:0x49bd4]
 proof=control_proof.certify(a,b);(O/'control-proof.json').write_text(json.dumps(proof,indent=2)+'\n')
 rw=list(struct.unpack('>106I',raw));tw=list(struct.unpack('>106I',retail));rows=[]
 def tag(rs):return ';'.join(k+':'+n for k,n in rs)if rs else'-'
 for i,(x,y)in enumerate(zip(a,b)):
  if x==y:continue
  off=4*i;assert 40<=i<55
  rows.append([OWNER,FN,f'0x{off:03X}',f'0x{rw[i]:08X}',f'0x{tw[i]:08X}',tag(rr.get(off,[])),tag(tr.get(off,[])),'Normalize the closed equivalent EEPROM fallback branch graph','','','false'])
 assert len(rows)==12
 for off,rs in rr.items():
  if rs[0][1]!='.rodata':continue
  assert len(rs)==1 and rs[0][0]in('R_MIPS_HI16','R_MIPS_LO16');target=tr[off];assert target[0][0]==rs[0][0]and target[0][1]in('jtbl_80096964','jtbl_80096980')
  rows.append([OWNER,FN,f'0x{off:03X}',f'0x{rw[off//4]:08X}',f'0x{tw[off//4]:08X}',tag(rs),tag(target),'Bind the two proven EEPROM dispatch tables to retained retail data','','','false'])
 assert len(rows)==16
 base=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(base.decode())));out=io.StringIO(newline='');writer=csv.writer(out,lineterminator='\n')
 for row in rows:assert len(row)==len(fields);writer.writerow(row)
 (O/'guard-additions.csv').write_bytes(out.getvalue().encode());(O/'selected-guards.csv').write_bytes(base+out.getvalue().encode())
 normalized=bytearray(raw);nr={k:list(v)for k,v in rr.items()}
 for row in rows:
  off=int(row[2],0);assert tag(nr.get(off,[]))==row[5]and int.from_bytes(normalized[off:off+4],'big')==int(row[3],0);normalized[off:off+4]=int(row[4],0).to_bytes(4,'big')
  nr.pop(off,None)
  if row[6]!='-':nr[off]=[tuple(v.split(':',1))for v in row[6].split(';')]
 assert(bytes(normalized),nr)==(retail,tr);assemble(assembly(retail,tr,FN),O/'normalized-target.o')
 where=O/'qualified-owner';where.mkdir(exist_ok=True);outputs=[]
 for mode,path in [('before',before),('selected',obj)]:
  guard=B/'conker/retail_word_patches.us.csv'if mode=='before'else O/'selected-guards.csv'
  for kind in ('generic','generated'):
   text=restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guard),B/'conker/asm/48FD0.s')if kind=='generic'else pg.emit_padded_assembly(path,B/'conker/asm/48FD0.s',filename=OWNER,word_patches_path=guard);target=where/(mode+'-'+kind+'.o');assemble(text,target)
   if mode=='before':assert target.read_bytes()==(B/'conker/build/src/game/generated_48FD0.c.o').read_bytes()
   else:assert payload(target,FN)==(retail,tr)and same_functions(where/('before-'+kind+'.o'),target,(FN,))==7 and normalized_pools(target)==normalized_pools(where/('before-'+kind+'.o'));outputs.append(target)
 assert outputs[0].read_bytes()==outputs[1].read_bytes()
 q=dict(words=106,slot_words=109,alignment_words=3,raw_frame=24,retail_frame=24,guards=16,closed_CFG_guard_words=12,table_binding_guards=4,structural_cases=proof['structural_cases'],raw_neighbors=7,normalized_neighbors=7,both_before_objects_equal_frozen=True,both_complete_padders_equal=True,normalized_pools_unchanged=True,table_qualification=table,all106_words_accounted=True,source_profile_unchanged=True,source_sha256=sha(O/'selected-source.c'),padded_sha256=sha(outputs[0]),guards_sha256=sha(O/'selected-guards.csv'),new_diagnostics=0,source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'objects.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
