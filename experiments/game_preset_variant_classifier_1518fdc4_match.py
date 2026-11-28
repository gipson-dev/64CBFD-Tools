"""Screen complete classifier C decoded independently from the frozen retail tables."""
from pathlib import Path
from tools.experiments import game_preset_variant_classifier_1518fdc4_packet as target_packet
import hashlib,json,re,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments.game_remaining_donor_candidates import function_span
compile_owner=target_packet.compile_owner
from tools.experiments.game_actor_state_tick_integration import same_functions,elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_classifier_candidates import sections
FN='func_1518FDC4';ENTRY=0x1518fdc4;HIGH=0x800a7b7c;LOW=0x800a7d64
def screen_main():
 assert json.loads((O/'anchor.json').read_bytes())['matching_credit']==0
 elf=(B/'conker/build/conker.us.elf').read_bytes();rom=(R/'conker/conker.us.bin').read_bytes();words=struct.unpack_from('>158I',rom,0x1bd274)
 assert words[:3]==(0xafa60008,0x30ce00ff,0x01c03025)and words[-3:]==(0x1025,0x3e00008,0)
 tables=[struct.unpack_from('>'+str(n)+'I',elf,elf_slot_offset(elf,a,n*4))for a,n in((HIGH,122),(LOW,23))];high,low=tables;groups={};mapping={}
 for kind in range(256):
  dest=low[kind]if kind<23 else high[kind-59]if 59<=kind<=180 else ENTRY+620
  if dest==ENTRY+620:mapping[kind]=None;continue
  i=(dest-ENTRY)//4;assert dest==ENTRY+4*i and 23<=i<155
  w=words[i];value=w&65535 if w>>26==9 else 0;branch=i+1 if w>>26==9 else i
  if w>>26==9:assert w>>21==0x120 and 1<=value<=18
  assert words[branch]>>16==0x18c0 and words[branch+1]>>26==40 and words[branch+1]>>21&31==5
  groups.setdefault(dest,dict(types=[],index=value))['types'].append(kind);mapping[kind]=value
 assert len(groups)==19 and sum(v is not None for v in mapping.values())==34
 source=(B/'conker/src/game/generated_1BA1D0.c').read_text();a,z=function_span(source,FN)
 body='/* Classify the record preset; only variant zero accepts a supported type. */\ns32 '+FN+'(u8 *record, u8 *presetIndex, u8 variant) {\n    switch (record[4]) {\n'
 for dest,g in sorted(groups.items()):
  body+=''.join('        case 0x%X:\n'%k for k in g['types'])+f'            *presetIndex = {g["index"]};\n            if (variant > 0) {{\n                return 0;\n            }}\n            return 1;\n'
 body+='        default:\n            return 0;\n    }\n}\n'
 selected=source[:a]+body+source[z:];assert selected.count('s32 func_1518FDC4();')==1
 selected=selected.replace('s32 func_1518FDC4();','s32 func_1518FDC4(u8 *record, u8 *presetIndex, u8 variant);')
 (O/'screen-source.c').write_bytes(selected.encode());(O/'inspection.json').write_text(json.dumps(dict(groups=list(groups.values()),mapping=mapping),indent=2)+'\n')
 before,bd=compile_owner(R,O,source,'screen-before');after,ad=compile_owner(R,O,selected,'screen-owner');norm=lambda t:re.sub(r'cfe: Warning 712: [^\n]+, line \d+:','cfe: Warning 712:',t);assert norm(bd)==norm(ad)
 raw,refs=payload(after,FN);syms={n:HIGH if n=='.rodata'else int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};bound=bound_blob(raw,refs,syms);expected=list(words)
 neighbors=same_functions(before,after,(FN,'func_1519003C'));assert neighbors==59
 selector,srefs=payload(after,'func_1519003C');selector_bound=bound_blob(selector,srefs,{n:HIGH if n=='.rodata'else int(n.rsplit('_',1)[1],16)for rows in srefs.values()for _,n in rows})
 assert struct.pack('>120I',*selector_bound)==rom[0x1bd4ec:0x1bd6cc]
 q=dict(function=FN,raw_words=len(raw)//4,retail_words=158,exact_bound_words=sum(a==b for a,b in zip(bound,expected)),bound_equal=bound==expected,binding_positions=len(refs),unchanged_raw_neighbors=neighbors,retained_selector120_bound_words_exact=True,forward_prototype_now_explicit=True,pool_sections={n:len(v[1])for n,v in sections(after).items()if n.startswith(('.rodata','.rdata','.lit'))},source_sha256=hashlib.sha256(selected.encode()).hexdigest(),preexisting_warnings=bd.count('Warning 712'),new_warnings=0,source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)


"""Audit the expanded owner pool, both complete padders and GNU original truth."""
from pathlib import Path
import hashlib,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline'
from tools.experiments import game_preset_pointer_selector_1519003c_match as prior
from tools.tests.game_owner_pool import normalized_pools
FN='func_1518FDC4';ENTRY=0x1518fdc4;ANCHOR='jtbl_800A7B7C';HIGH=0x800a7b7c;OLDHIGH=0x800a7dc0;OTHER='func_1519003C'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def syms(refs,anchor):return{n:anchor if n=='.rodata'else int(n.rsplit('_',1)[1],16)for rows in refs.values()for kind,n in rows if kind!='R_MIPS_PC16'}
def bound(path,fn,anchor):
 raw,refs=prior.payload(path,fn);return prior.bound_blob(raw,refs,syms(refs,anchor))
def pool_ids():
 elf=(B/'conker/build/conker.us.elf').read_bytes();expected=[];offset=0
 for fn,entry,high in((FN,ENTRY,HIGH),(OTHER,0x1519003c,OLDHIGH)):
  for address,n in((high,122),(high+488,23)):
   values=struct.unpack_from('>'+str(n)+'I',elf,prior.elf_slot_offset(elf,address,n*4))
   expected +=[(offset+4*i,fn,v-entry)for i,v in enumerate(values)];offset+=n*4
 assert offset==1160;return tuple(expected)
def validate_pool(path):
 pools=normalized_pools(path);data,ids=pools['.rodata'];assert len(data)==1168 and not any(data)and ids==pool_ids();return pools
def pad_main():
 assert json.loads((O/'screen.json').read_bytes())['bound_equal'];raw=O/'screen-owner.o';before=O/'screen-before.o';validate_pool(raw)
 master=(B/'conker/asm/1BA1D0.s').read_text();body=master.split('glabel '+FN+'\n',1)[1].split('endlabel '+FN,1)[0]
 original='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\nglabel '+FN+'\n'+body+'endlabel '+FN+'\n.size '+FN+',.-'+FN+'\n'
 (O/'original-target.s').write_text(original);originalobj=O/'original-target.o';prior.assemble(original,originalobj);truth,refs=prior.payload(originalobj,FN);assert len(truth)==632 and len(refs)==6
 internal={at:rows for at,rows in refs.items()if rows[0][0]=='R_MIPS_PC16'};assert internal=={32:[('R_MIPS_PC16','.L15190030')],64:[('R_MIPS_PC16','.L15190030')]},internal
 script=O/'original-linked.ld';script.write_text(f'SECTIONS {{ .text 0x{ENTRY:X} : SUBALIGN(4) {{ *(.text) }} }}\n');linked=O/'original-linked.elf'
 p=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-e',FN,*[f'--defsym={n}=0x{v:X}'for n,v in syms(refs,HIGH).items()],'-o',str(linked),str(originalobj)],capture_output=True,text=True);assert p.returncode==0,p.stderr
 truthblob=prior.sections(linked)['.text'][1];assert not any(truthblob[632:]);expected=list(struct.unpack_from('>158I',truthblob));rom=(R/'conker/conker.us.bin').read_bytes();assert truthblob[:632]==rom[0x1bd274:0x1bd4ec]and bound(raw,FN,HIGH)==expected
 where=O/'pad-screen';where.mkdir(exist_ok=True);hashes={};others_expected=list(struct.unpack_from('>120I',rom,0x1bd4ec))
 for phase,obj,anchor in(('before',before,'jtbl_800A7DC0'),('selected',raw,ANCHOR)):
  for kind in('generic','generated'):
   args=dict(rodata_symbol=anchor,word_patches_path=B/'conker/retail_word_patches.us.csv')
   if kind=='generic':
    text=prior.pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt','generated_1BA1D0',**args);text=prior.restore_labels(text,B/'conker/asm/1BA1D0.s')
   else:text=prior.pg.emit_padded_assembly(obj,B/'conker/asm/1BA1D0.s',filename='generated_1BA1D0',**args)
   path=where/(phase+'-'+kind+'.o');prior.assemble(text,path);hashes[phase+'-'+kind]=sha(path)
   assert normalized_pools(path)['.rodata']is None
   if phase=='before':assert path.read_bytes()==(B/'conker/build/src/game/generated_1BA1D0.c.o').read_bytes()
   else:
    assert prior.same_functions(path,where/('before-'+kind+'.o'),(FN,OTHER))==59
    assert bound(path,FN,HIGH)==expected and bound(path,OTHER,HIGH)==others_expected
   names=prior.named(path);oldnames=prior.named(B/'conker/build/src/game/generated_1BA1D0.c.o')
   labels={n:v for n,v in oldnames.items()if n.startswith('.L')};assert len(labels)==58
   for n,v in labels.items():assert names[n]==v,(n,names[n],v)
  assert(where/(phase+'-generic.o')).read_bytes()==(where/(phase+'-generated.o')).read_bytes()
 # The retained selector's raw table addends migrate by 580 bytes. Validate
 # the whole 120-word dependency, rather than excluding the changed function.
 assert bound(before,OTHER,OLDHIGH)==bound(raw,OTHER,HIGH)==others_expected
 blob=raw.read_bytes();offset=prior.section_file_offset(raw,'.rodata');control=O/'pool-control.o';rejections=0
 expectedids=pool_ids()
 for i in range(290):
  damaged=bytearray(blob);damaged[offset+4*i+3]^=4;control.write_bytes(damaged)
  try:
   data,ids=normalized_pools(control)['.rodata'];assert len(data)==1168 and not any(data)and ids==expectedids
  except AssertionError:rejections+=1
  else:raise AssertionError(('Changed entry accepted',i))
 assert rejections==290
 selected=(O/'screen-source.c').read_bytes();(O/'selected-source.c').write_bytes(selected)
 q=dict(body_words=158,slot_words=158,frame=0,alignment_words=0,new_guards=0,direct_bound_words=158,external_binding_positions=4,original_internal_PC16_bindings=2,compiler_jump_table_entries=290,new_classifier_table_entries=145,retained_selector_table_entries=145,compiler_pool_tail_padding_bytes=8,original_selector_pool_shift_bytes=580,pool_entry_negative_controls=290,raw_and_padded_other_neighbors=59,retained_selector120_bound_words_exact=True,both_before_objects_equal_frozen=True,both_complete_padders_equal=True,retail_exported_case_aliases_retained=58,forward_prototype_now_explicit=True,guard_history_unchanged=True,padder_hashes=hashes,raw_sha256=hashlib.sha256(prior.payload(raw,FN)[0]).hexdigest(),padded_sha256=hashes['selected-generated'],source_sha256=hashlib.sha256(selected).hexdigest(),source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)


from functools import lru_cache
LOW=HIGH+488;OWNER='generated_1BA1D0'
assemble=prior.assemble;named=prior.named;section_file_offset=prior.section_file_offset
pg=prior.pg;pc=prior.pc;diagnostics=prior.diagnostics
@lru_cache(maxsize=1)
def tables():
 elf=(B/'conker/build/conker.us.elf').read_bytes()
 return tuple(tuple(struct.unpack_from('>'+str(n)+'I',elf,elf_slot_offset(elf,a,n*4)))for a,n in((HIGH,122),(LOW,23),(OLDHIGH,122),(OLDHIGH+488,23)))
@lru_cache(maxsize=1)
def retail_map():
 high,low,_,_=tables();rom=(R/'conker/conker.us.bin').read_bytes();words=struct.unpack_from('>158I',rom,0x1bd274);out=[]
 for kind in range(256):
  dest=low[kind]if kind<23 else high[kind-59]if 59<=kind<=180 else ENTRY+620
  if dest==ENTRY+620:out.append(None);continue
  i=(dest-ENTRY)//4;assert ENTRY+4*i==dest and 23<=i<155
  w=words[i];value=w&65535 if w>>26==9 else 0;branch=i+1 if w>>26==9 else i
  assert words[branch]>>16==0x18c0 and words[branch+1]>>26==40 and words[branch+1]>>21&31==5
  out.append(value)
 assert len(set(out)-{None})==19 and sum(v is not None for v in out)==34;return tuple(out)
def main():
 target_packet.prepare()
 screen_main();pad_main()
 return json.loads((O/'pad-screen.json').read_bytes())
if __name__=='__main__':main()
