"""Four actual entry rebases and both padders' word/empty-relocation guards."""
from pathlib import Path
from tools.experiments import game_state_command_update_150f5a54_packet as target_packet
import csv,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';from tools.experiments import game_state_command_update_150f5a54_objects as objects
from tools.experiments import game_state_command_update_150f5a54_match as guard_padder
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
def headers(data):
 h=struct.unpack_from('>16sHHIIIIIHHHHHH',data);hs=[struct.unpack_from('>10I',data,h[6]+i*h[11])for i in range(h[12])];s=hs[h[13]];names=data[s[4]:s[4]+s[5]];return h,hs,names
def emit(path,kind):
 return guard_padder.pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt','generated_1228D0',word_patches_path=O/'selected-guards.csv')if kind=='generic'else guard_padder.pg.emit_padded_assembly(path,B/'conker/asm/1228D0.s',filename='generated_1228D0',word_patches_path=O/'selected-guards.csv')
def main():
 target_packet.prepare()
 where=O/'rebases';where.mkdir(exist_ok=True);routes=[];truth=(O/'original-function.bin').read_bytes()
 for label,path in(('retail','original-function.o'),('raw','selected-owner.o'),('generic','pad-screen/selected-generic.o'),('generated','pad-screen/selected-generated.o')):
  raw,refs=objects.payload(O/path,objects.FN);assert len(raw)==436 and not refs;obj=where/(label+'.o');guard_padder.assemble((O/'original-function.s').read_text()if label=='retail'else assembly(raw,refs,objects.FN),obj);routes.append((label,obj,raw))
 links=0;entries=[]
 for group in range(4):
  entry=objects.ENTRY+group*0x1000000;entries.append(hex(entry))
  for label,obj,raw in routes:
   ld=where/(str(group)+'-'+label+'.ld');elf=ld.with_suffix('.elf');ld.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n'%entry)
   q=subprocess.run(['mips-linux-gnu-ld','-EB','-m','elf32btsmip','-T',str(ld),'-e',objects.FN,str(obj),'-o',str(elf)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
   address,text=sections(elf)['.text'];assert address==entry and text[:436]==raw and text[436:]==bytes(len(text)-436)
   if label!='raw':assert text[:436]==truth
   links+=1
 row=next(r for r in csv.DictReader((O/'selected-guards.csv').open(newline=''))if r['function']==objects.FN);index=int(row['offset'],16);value=guard_padder.pg.parse_object(O/'selected-owner.o')[1][objects.FN]['value'];base=(O/'selected-owner.o').read_bytes();h,hs,names=headers(base)
 text=next(s for s in hs if names[s[0]:].split(b'\0',1)[0]==b'.text');raw=bytearray(base);at=text[4]+value+index;struct.pack_into('>I',raw,at,struct.unpack_from('>I',raw,at)[0]^(1<<16));bad_word=where/'wrong-expected-word.o';bad_word.write_bytes(raw)
 rel_index=next(i for i,s in enumerate(hs)if names[s[0]:].split(b'\0',1)[0]==b'.rel.text');rel=hs[rel_index];existing=base[rel[4]:rel[4]+rel[5]];info=next(struct.unpack_from('>II',existing,i)[1]for i in range(0,len(existing),8)if struct.unpack_from('>II',existing,i)[1]&255==5)
 raw=bytearray(base);raw.extend(bytes((-len(raw))%4));offset=len(raw);raw.extend(existing+struct.pack('>II',value+index,info));updated=list(rel);updated[4]=offset;updated[5]=len(existing)+8;struct.pack_into('>10I',raw,h[6]+rel_index*h[11],*updated);bad_rel=where/'unexpected-guard-relocation.o';bad_rel.write_bytes(raw)
 tests={}
 for label,path,word in(('wrong-expected-word',bad_word,'patch'),('unexpected-guard-relocation',bad_rel,'reloc')):
  for kind in('generic','generated'):
   try:emit(path,kind)
   except ValueError as e:assert word in str(e).lower()and objects.FN in str(e);tests[kind+'-'+label]=str(e)
   else:raise AssertionError(('Fail-closed control passed',kind,label))
 q=dict(actual_GNU_links=links,entry_rebases=entries,zero_external_bindings=True,HI16_LO16_seam_claimed=False,all109_normalized_words_exact=True,raw_GNU_links_equal_raw_body=True,unexpected_relocation_added_without_removing_neighbor_binding=True,fail_closed_controls=tests,source_installed=target_packet.installed(),matching_credit=0)
 (O/'rebases.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
