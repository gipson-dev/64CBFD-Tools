"""Complete selector owner, original jump-table pool and explicit alias namespace."""
from pathlib import Path
from tools.experiments import game_preset_pointer_selector_1519003c_packet as target_packet
from functools import lru_cache
import hashlib,json,re,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools import pad_generated_object as pg
sys.modules.setdefault('pad_generated_object',pg)
from tools import pad_c_object as pc
from tools.experiments.game_remaining_donor_candidates import function_span as scalar_span
compile_owner=target_packet.compile_owner
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions,elf_slot_offset
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_local_vector_transform_15117da4_match import restore_labels
from tools.tests.game_owner_pool import normalized_pools
FN='func_1519003C';OWNER='generated_1BA1D0';ENTRY=0x1519003c;ANCHOR='jtbl_800A7DC0';HIGH=0x800a7dc0;LOW=0x800a7fa8
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def function_span(source,name):
 try:return scalar_span(source,name)
 except ValueError:
  matches=list(re.finditer(r'^u8\s*\*\s*'+re.escape(name)+r'\s*\([^;{}]*\)\s*\{',source,re.M));assert len(matches)==1,(name,len(matches))
  start=matches[0].start();opening=source.index('{',start);depth=0
  for token in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[{}]',source[opening:]):
   if token.group()=='{':depth+=1
   elif token.group()=='}':
    depth-=1
    if depth==0:return start,opening+token.end()
  raise AssertionError('Unclosed pointer-returning definition')
def diagnostics(text):return re.sub(r'cfe: Warning 712: [^\n]+, line \d+:','cfe: Warning 712:',text)
@lru_cache(maxsize=1)
def tables():
 elf=(B/'conker/build/conker.us.elf').read_bytes()
 return tuple(tuple(struct.unpack_from('>'+str(n)+'I',elf,elf_slot_offset(elf,a,4*n)))for a,n in((HIGH,122),(LOW,23)))
def retail_map():
 high,low=tables();words=struct.unpack_from('>120I',(R/'conker/conker.us.bin').read_bytes(),0x1bd4ec);out=[]
 assert words[115:]==(0x00001825,0xaca00000,0x00601025,0x03e00008,0)
 for kind in range(256):
  dest=low[kind]if kind<23 else high[kind-59]if 59<=kind<=180 else ENTRY+460
  if dest==ENTRY+460:out.append(0);continue
  i=(dest-ENTRY)//4;assert dest==ENTRY+4*i and 20<=i<115
  a,b,c,d,e=words[i:i+5];reg=b>>16&31
  assert a>>16==0x3c03 and b>>21==0x120 and b&65535==1 and c>>16==0x2463
  assert d>>16==0x1000 and i+4+(((d&65535)^32768)-32768)==117
  assert e==0xaca00000|(reg<<16)
  out.append(((a&65535)<<16)+(((c&65535)^32768)-32768))
 assert len(set(out)-{0})==19 and sum(bool(v)for v in out)==30;return out
def symbols(refs):return{n:HIGH if n=='.rodata'else int(n.rsplit('_',1)[1],16)for rr in refs.values()for kind,n in rr if kind!='R_MIPS_PC16'}
def assemble(text,path):
 src=path.with_suffix('.assembled.s');src.write_text(text)
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I',str(R/'conker/include'),'-o',str(path),str(src)],capture_output=True,text=True);assert q.returncode==0,q.stderr
def link_target(obj,path,entry,syms):
 script=path.with_suffix('.ld');script.write_text(f'SECTIONS {{ .text 0x{entry:X} : SUBALIGN(4) {{ *(.text) }} }}\n')
 q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-e',FN,*[f'--defsym={n}=0x{v:X}'for n,v in syms.items()],'-o',str(path),str(obj)],capture_output=True,text=True);assert q.returncode==0,q.stderr
 blob=sections(path)['.text'][1];assert not any(blob[480:]);return list(struct.unpack_from('>120I',blob))
def named(path):
 data=path.read_bytes();h=pg.ELF_HEADER.unpack_from(data);headers=[pg.SECTION_HEADER.unpack_from(data,h[6]+i*h[11])for i in range(h[12])];sh=headers[h[13]];strings=data[sh[4]:sh[4]+sh[5]];sn={pg.read_c_string(strings,v[0]):(i,v)for i,v in enumerate(headers)}
 tab=sn['.symtab'][1];st=headers[tab[6]];ss=data[st[4]:st[4]+st[5]];out={}
 for p in range(tab[4],tab[4]+tab[5],tab[9]or pg.SYMBOL.size):
  n,v,size,info,other,index=pg.SYMBOL.unpack_from(data,p);name=pg.read_c_string(ss,n)
  if name:out[name]=(v,size,info,other,pg.read_c_string(strings,headers[index][0])if index<len(headers)else index)
 return out
def section_file_offset(path,name):
 data=path.read_bytes();h=pg.ELF_HEADER.unpack_from(data);headers=[pg.SECTION_HEADER.unpack_from(data,h[6]+i*h[11])for i in range(h[12])];st=headers[h[13]];strings=data[st[4]:st[4]+st[5]]
 matches=[q for q in headers if pg.read_c_string(strings,q[0])==name];assert len(matches)==1;return matches[0][4]
def alias_namespace(generic,generated):
 small,full=named(generic),named(generated);assert not set(small)-set(full)
 master=(B/'conker/asm/1BA1D0.s').read_text();base=int(re.search(r'/\*\s+[0-9A-F]+\s+([0-9A-F]+)',master)[1],16)
 labels={n:int(va,16)for n,va in re.findall(r'jlabel\s+(\S+)\s*\n\s*/\*\s+[0-9A-F]+\s+([0-9A-F]+)',master)}
 assert len(labels)==58 and set(full)-set(small)==set(labels)
 for n in labels:assert full[n]==(labels[n]-base,0,16,0,'.text'),(n,full[n])
 assert all(full[n]==v for n,v in small.items())
 a,b=sections(generic),sections(generated);assert set(a)==set(b)
 assert {n for n in a if a[n][1]!=b[n][1]}<={'.rel.text','.symtab','.strtab'}
 assert same_functions(generic,generated,())==61;return len(labels)
def expected_pool():
 high,low=tables();return tuple((4*i,FN,v-ENTRY)for i,v in enumerate((*high,*low)))
def validate_pool(path):
 pools=normalized_pools(path);data,ids=pools['.rodata'];assert len(data)==592 and not any(data)and ids==expected_pool();return pools
def main():
 target_packet.prepare()
 source=target_packet.MANIFEST['selected_source'];old=(B/'conker/src/game/generated_1BA1D0.c').read_text();assert sha(O/'selected-source.c')=='f0a66d4036ea5b5568baa0366acf6a198e49dc2c125b320e8459ae1ba0db56a4'
 before,bd=compile_owner(R,O,old,'before-qualified');after,ad=compile_owner(R,O,source,'selected-owner');assert diagnostics(ad)==diagnostics(bd)and bd.count('Warning 712')==4
 assert same_functions(before,after,(FN,))==60
 beforep=normalized_pools(before);afterp=validate_pool(after);assert beforep['.rodata']is None and beforep['.data']==afterp['.data']
 master=(B/'conker/asm/1BA1D0.s').read_text();body=master.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0]
 original='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\nglabel '+FN+'\n'+body+'endlabel '+FN+'\n.size '+FN+',.-'+FN+'\n'
 (O/'original-target.s').write_text(original);assemble(original,O/'original-target.o');truth,tr=payload(O/'original-target.o',FN);raw,refs=payload(after,FN)
 words=bound_blob(raw,refs,symbols(refs));assert len(raw)==len(truth)==480 and len(refs)==42 and len(tr)==44
 assert {at:rows for at,rows in tr.items()if rows[0][0]=='R_MIPS_PC16'}=={20:[('R_MIPS_PC16','.L15190208')],52:[('R_MIPS_PC16','.L15190208')]}
 linked=link_target(O/'original-target.o',O/'original-linked.elf',ENTRY,symbols(tr))
 assert words==linked and struct.pack('>120I',*words)==(R/'conker/conker.us.bin').read_bytes()[0x1bd4ec:0x1bd6cc]
 assert len(retail_map())==256
 where=O/'qualified-owner';where.mkdir(exist_ok=True);hashes={}
 for phase,obj in(('before',before),('selected',after)):
  for kind in('generic','generated'):
   args=dict(rodata_symbol=ANCHOR,word_patches_path=B/'conker/retail_word_patches.us.csv')
   if kind=='generic':
    text=pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,**args);assemble(text,where/(phase+'-generic-bare.o'));text=restore_labels(text,B/'conker/asm/1BA1D0.s')
   else:text=pg.emit_padded_assembly(obj,B/'conker/asm/1BA1D0.s',filename=OWNER,**args)
   path=where/(phase+'-'+kind+'.o');assemble(text,path)
   if phase=='before':assert path.read_bytes()==(B/'conker/build/src/game/generated_1BA1D0.c.o').read_bytes()
   if phase=='selected':
    assert same_functions(path,where/('before-'+kind+'.o'),(FN,))==60
    emitted,er=payload(path,FN);assert bound_blob(emitted,er,symbols(er))==words
   assert normalized_pools(path)['.rodata']is None
   hashes[phase+'-'+kind]=sha(path)
  assert alias_namespace(where/(phase+'-generic-bare.o'),where/(phase+'-generated.o'))==58
  assert(where/(phase+'-generic.o')).read_bytes()==(where/(phase+'-generated.o')).read_bytes()
 data=after.read_bytes();offset=section_file_offset(after,'.rodata');control=O/'pool-control.o';rejects=0
 assert offset>=pg.ELF_HEADER.size and data[offset:offset+592]==sections(after)['.rodata'][1]
 for i in range(145):
  bad=bytearray(data);bad[offset+4*i+3]^=4;control.write_bytes(bad)
  try:validate_pool(control)
  except AssertionError:rejects+=1
  else:raise AssertionError(('altered compiler table entry accepted',i))
 assert rejects==145
 a,z=function_span(source,FN);aa,zz=function_span(old,FN);assert source[z:].lstrip()==old[zz:].lstrip()
 q=dict(body_words=120,slot_words=120,frame=0,alignment_words=0,new_guards=0,direct_bound_words=120,external_binding_positions=42,original_internal_PC16_bindings=2,compiler_jump_table_entries=145,compiler_pool_tail_padding_bytes=12,pool_entry_negative_controls=rejects,
  raw_and_padded_neighbors=60,raw_bound_words_exact=True,actual_generated_before_object_equal_frozen=True,both_before_objects_equal_frozen=True,both_complete_padders_equal=True,both_complete_padder_function_payloads_equal=True,generic_original_aliases_restored=58,bare_generic_namespace_difference_accounted=True,retail_case_aliases_retained=True,
  preexisting_compiler_warnings=4,new_compiler_warnings=0,guard_history_unchanged=True,source_sha256=sha(O/'selected-source.c'),raw_sha256=hashlib.sha256(raw).hexdigest(),padded_sha256=hashes['selected-generated'],padder_hashes=hashes,source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'objects.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
