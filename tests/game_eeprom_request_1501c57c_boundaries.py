"""Every body word/binding/guard, retained table controls, and independent GNU links."""
from pathlib import Path
from tools.experiments import game_eeprom_request_1501c57c_packet as target_packet
import csv,io,json,struct,subprocess,sys
from tools.experiments import game_eeprom_request_1501c57c_match as objects
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';FN='func_1501C57C';OWNER='generated_48FD0'
def assemble(text,path):
 src=path.with_suffix('.s');src.write_text(text);p=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I',str(R/'conker/include'),'-o',str(path),str(src)],capture_output=True,text=True);assert p.returncode==0,p.stderr
def main():
 target_packet.prepare()
 raw,refs=payload(O/'selected-owner.o',FN);truth=objects.canonical(*payload(O/'original-target.o',FN));w=O/'boundaries';w.mkdir(exist_ok=True)
 layoutrows=(B/'conker/retail_layout.us.txt').read_text().splitlines();selected=[s for s in layoutrows if s.split(',')[1:3]==[OWNER,FN]];assert len(selected)==1;layout=w/'layout.csv';layout.write_text(layoutrows[0]+'\n'+selected[0]+'\n')
 header=(O/'selected-guards.csv').read_text().splitlines()[0]+'\n';guards=w/'guards.csv';added=list(csv.reader(io.StringIO((O/'guard-additions.csv').read_text())));assert len(added)==16
 def save(values):
  out=io.StringIO(newline='');out.write(header);csv.writer(out,lineterminator='\n').writerows(values);guards.write_text(out.getvalue())
 save(added);emitters=[lambda p:pc.emit_padded_assembly(p,layout,OWNER,word_patches_path=guards),lambda p:pg.emit_padded_assembly(p,O/'original-target.s',filename=OWNER,word_patches_path=guards)]
 obj=w/'raw.o';assemble(assembly(raw,refs,FN),obj);outputs=[]
 for i,emit in enumerate(emitters):
  path=w/f'padded-{i}.o';assemble(emit(obj),path);assert payload(path,FN)==truth;outputs.append(path)
 manual=bytearray(raw);mr={k:list(v)for k,v in refs.items()}
 for row in added:
  off=int(row[2],0);assert int.from_bytes(manual[off:off+4],'big')==int(row[3],0);manual[off:off+4]=int(row[4],0).to_bytes(4,'big');mr.pop(off,None)
  if row[6]!='-':mr[off]=[tuple(v.split(':',1))for v in row[6].split(';')]
 assert(bytes(manual),mr)==truth;manual_obj=w/'manual.o';assemble(assembly(manual,mr,FN),manual_obj)
 visible=word_reject=bind_visible=bind_reject=injected=removed=0
 for off in range(0,424,4):
  bad=bytearray(raw);bad[off+3]^=4;path=w/'changed.o';assemble(assembly(bad,refs,FN),path)
  for i,emit in enumerate(emitters):
   try:text=emit(path)
   except ValueError as error:assert 'stale 'in str(error);word_reject+=1
   else:out=w/f'visible-{i}.o';assemble(text,out);assert payload(out,FN)!=truth;visible+=1
 for off in refs:
  bad={k:list(v)for k,v in refs.items()};kind,name=bad[off][0];bad[off]=[(kind,name+'_wrong')];path=w/'wrong-binding.o';assemble(assembly(raw,bad,FN),path)
  for i,emit in enumerate(emitters):
   try:text=emit(path)
   except ValueError as error:assert 'stale 'in str(error);bind_reject+=1
   else:out=w/f'binding-visible-{i}.o';assemble(text,out);assert payload(out,FN)!=truth;bind_visible+=1
 for row in added:
  off=int(row[2],0);bad={k:list(v)for k,v in refs.items()};bad[off]=[('R_MIPS_LO16','D_guard_injected')];path=w/'injected.o';assemble(assembly(raw,bad,FN),path)
  for emit in emitters:
   try:emit(path)
   except ValueError as error:assert 'stale 'in str(error);injected+=1
   else:raise AssertionError(('Unexpected binding accepted',off))
  save([r for r in added if r is not row])
  for i,emit in enumerate(emitters):
   out=w/f'missing-guard-{i}.o';assemble(emit(obj),out);assert payload(out,FN)!=truth;removed+=1
  save(added)
 assert(visible,word_reject,bind_visible,bind_reject,injected,removed)==(180,32,68,16,32,32),(visible,word_reject,bind_visible,bind_reject,injected,removed)
 path=w/'oversize.o';assemble(assembly(raw+bytes(16),refs,FN),path);overflow=[]
 for emit in emitters:
  try:text=emit(path)
  except ValueError as error:overflow.append(dict(result='rejected',reason=str(error)))
  else:assert '__retail_overflow_'+FN in text;overflow.append(dict(result='visible overflow'))
 # The code padder intentionally discards new compiler pools. This independent
 # gate proves their exact retained-data identities and rejects corrupt entries.
 data=(O/'selected-owner.o').read_bytes();h=pg.ELF_HEADER.unpack_from(data);sh=[pg.SECTION_HEADER.unpack_from(data,h[6]+i*h[11])for i in range(h[12])];strings=sh[h[13]];names=data[strings[4]:strings[4]+strings[5]];indexed={pg.read_c_string(names,s[0]):(i,s)for i,s in enumerate(sh)};roindex,ro=indexed['.rodata'];rel=next(s for s in sh if s[1]==9 and s[7]==roindex);assert rel[5]//8==14
 table_payload=table_binding=0
 def reject_table(blob):
  path=w/'bad-table-owner.o';path.write_bytes(blob)
  try:objects.qualify_tables(path)
  except(AssertionError,ValueError):return
  raise AssertionError('Corrupt table accepted')
 for i in range(14):
  bad=bytearray(data);bad[ro[4]+4*i+3]^=4;reject_table(bad);table_payload+=1
  bad=bytearray(data);at=rel[4]+8*i;loc,info=struct.unpack_from('>II',bad,at);assert info&255==2;struct.pack_into('>I',bad,at+4,info^1);reject_table(bad);table_binding+=1
 bad=bytearray(data);bad[ro[4]+63]=1;reject_table(bad)
 links=0;names={n for rows in refs.values()for _,n in rows}|{n for rows in truth[1].values()for _,n in rows}
 for group,low in enumerate((0,0x7ffc,0x8000,0xfffc)):
  entry=0x1501c57c+group*0x10000000;syms={};symbols=sorted(names-{'.rodata'})
  for i,name in enumerate(symbols):syms[name]=(0x15080000+group*0x10000000+i*0x1000+low)if name.startswith('func_')else(0x80010000+group*0x01000000+i*0x10000+((low+i*4)&65535))
  syms['.rodata']=0x80110000+group*0x01000000+low;expected=bound_blob(*truth,syms)
  for tag,path in [('raw',obj),('manual',manual_obj),('retail',O/'normalized-target.o'),('generic',outputs[0]),('generated',outputs[1])]:
   script=w/f'{group}-{tag}.ld';script.write_text(f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n');elf=script.with_suffix('.elf');p=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-e',FN,*[f'--defsym={n}=0x{v:X}'for n,v in syms.items()],'-o',str(elf),str(path)],capture_output=True,text=True);assert p.returncode==0,p.stderr;blob=sections(elf)['.text'][1];assert not any(blob[424:]);words=list(struct.unpack_from('>106I',blob));assert words==bound_blob(*payload(path,FN),syms)
   if tag!='raw':assert words==expected
   links+=1
 q=dict(all_word_mutations_visible_or_rejected=visible+word_reject,guard_word_rejections=word_reject,all_binding_mutations_visible_or_rejected=bind_visible+bind_reject,guard_binding_rejections=bind_reject,all16_guard_injected_binding_rejections=injected,all16_guard_removals_visible=removed,table_payload_controls=table_payload,table_binding_controls=table_binding,nonzero_table_alignment_rejected=True,GNU_links=links,independent_rebase_groups=4,signed_HI16_LO16_carries=True,two_table_addresses_rebased_independently=True,raw_manual_retail_generic_generated_routes=True,overflow=overflow,source_installed=target_packet.installed(),matching_credit=0)
 (O/'boundaries.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
