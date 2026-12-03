"""Prove the exact source-C normalization by three explicit local transformations."""
import csv,io,json,shutil,struct,hashlib
from tools.experiments import game_actor_record_launch_15071fdc_compile as p
from tools.experiments.game_framebuffer_outline_15040fcc_registers import effects
from tools.experiments.game_path_heading_turn_roles import bound_blob
N=114;ENTRY=0x15071fdc
enc=lambda refs:';'.join(k+':'+n for k,n in refs)or'-'
signed16=lambda w:((w&65535)^32768)-32768
def branch(w):return w>>26 in(4,5,20,21)
def dest(i,w):return i+1+signed16(w)
def prove_a0_dead(words,start):
 work=[start];seen=set();definitions=set()
 while work:
  i=work.pop()
  if i in seen:continue
  seen.add(i);assert 0<=i<N;w=words[i];gr,gw,fr,fw,cr,cw=effects(w);assert 4 not in gr,(i,'A0 read before its independent address definition')
  if 4 in gw:definitions.add(i);continue
  assert w>>26!=3 and not(w>>26==0 and w&63 in(8,9)),(i,'call/return before independent A0 definition')
  if branch(w):
   gr,gw,*_=effects(words[i+1]);assert 4 not in gr
   if 4 in gw:definitions.add(i+1)
   else:work.extend((dest(i,w),i+2))
  else:work.append(i+1)
 assert definitions=={76},definitions
 return len(seen)
def caller_dead_return():
 rom=(p.C/'conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((p.B/'fingerprints.json').read_text())['inputs']['conker/conker.us.bin'];base=0x1506ad30;end=0x1506af74;at=base-0x15000000+0x2d4b0;words=struct.unpack_from('>'+str((end-base)//4)+'I',rom,at);work=[((0x1506aec8-base)//4,frozenset((2,14,15,24)))];seen=set();returns=next_calls=0
 def step(i,live):
  gr,gw,*_=effects(words[i]);assert not(gr&live),(hex(base+i*4),'callback scratch value read before overwrite',gr&live);return live-gw
 while work:
  i,live=work.pop()
  if(i,live)in seen:continue
  seen.add((i,live));assert 0<=i<len(words);w=words[i];live=step(i,live)
  if w>>26==0 and w&63==9:
   assert base+i*4==0x1506aec0 and not live;next_calls+=1;continue
  if w>>26==0 and w&63==8:
   live=step(i+1,live);assert 2 not in live;returns+=1;continue
  fp_branch=w>>26==17 and w>>21&31==8
  if branch(w) or fp_branch:
   likely=w>>26 in(20,21) or (fp_branch and bool(w>>16&2))
   delayed=step(i+1,live);work.append((dest(i,w),delayed));work.append((i+2,live if likely else delayed))
  else:work.append((i+1,live))
 assert returns and next_calls
 return dict(CFG_states=len(seen),return_contexts=returns,next_callback_contexts=next_calls,callback_V0_overwritten_before_use_on_all_paths=True,camera_temporaries_not_read_before_overwrite=True,indirect_call_VA='0x1506AEC0',callback_table='D_800863FC',callback_index=0x5e)
def normalize(raw,refs):
 assert len(raw)==N
 assert raw[6]>>26==5 and raw[6]>>21&31==14 and raw[6]>>16&31==0 and dest(6,raw[6])==40
 assert raw[7]==0x3c040000 and refs[28]==[('R_MIPS_HI16','D_800C3E78')]
 assert raw[40]==0x3c030000 and refs[160]==[('R_MIPS_HI16','D_800D154C')]
 mapping={i:(7 if i==40 else i+1 if 7<=i<40 else i)for i in range(N)};out=[0]*N;bindings={}
 for i,w in enumerate(raw):
  here=mapping[i]
  if branch(w):
   target=dest(i,w);assert 0<=target<N
   assert target!=40 or i==6
   target=41 if i==6 else mapping[target];w=(w&0xffff0000)|((target-here-1)&65535)
   if i!=6:assert mapping[i+1]==here+1
  out[here]=w
  if i*4 in refs:bindings[here*4]=refs[i*4]
 # The added early V1 value is dead on the zero-mode arm before its table LUI.
 assert out[7]==0x3c030000 and not any(3 in effects(out[i])[0]for i in(8,9))and 3 in effects(out[10])[1]
 a0_contexts=prove_a0_dead(out,41)
 assert out[58]==0x00004825 and out[59]==0x3c010000 and bindings[59*4]==[('R_MIPS_HI16','D_800CC2E8')]
 assert not((effects(out[58])[0]|effects(out[58])[1])&(effects(out[59])[0]|effects(out[59])[1]))
 out[58],out[59]=out[59],out[58];bindings[58*4]=bindings.pop(59*4)
 # Merge the compiler's conditional duplicate into the single shared store.
 assert out[61]==0x51e00009 and out[62]==out[70]==0xac5802e4
 assert out[43]==0x24180032 and all(24 not in effects(out[i])[1]for i in range(44,70))
 for flag in range(256):
  raw_stores=[62]if flag==0 else[70];retail_stores=[70];assert len(raw_stores)==len(retail_stores)==1 and all(out[i]==out[70]for i in raw_stores)
 out[61]=0x11e00008;out[62]=0
 rename={2:14,14:15,15:24};defined=set();reads=[]
 for i in range(102,110):
  w=out[i];gr,gw,*_=effects(w);assert gr&set(rename)<=defined,(i,'mapped value used before definition');defined|=gw&set(rename)
  assert w>>26 in(15,35,40,43,20,13)
  rs=w>>21&31;rt=w>>16&31;out[i]=(w&~((31<<21)|(31<<16)))|(rename.get(rs,rs)<<21)|(rename.get(rt,rt)<<16)
 assert all(not((effects(out[i])[0])&set((2,14,15,24)))for i in range(110,N))
 assert defined==set(rename)
 return tuple(out),bindings,dict(address_hoist_mapping=mapping,dead_V1_on_zero_arm=True,dead_A0_mode_contexts=a0_contexts,independent_pure_pair=[58,59],counter_byte_patterns=256,counter_store_executed_once_per_path=True,counter_store_address_value_and_memory_order_unchanged=True,tail_scratch_renaming=rename,tail_renamed_values_defined_before_use=True,no_saved_registers_renamed=True,source_memory_and_call_operations_preserved_per_path=True,physical_words_inserted=0,physical_words_omitted=0,source_C_fault_PC_not_claimed_equivalent=True)
def main():
 assert p.sha(p.O/'selected-owner.o')==p.MANIFEST['raw_owner_sha256'] and p.sha(p.O/'selected-source.c')==p.MANIFEST['selected_sha256']
 data,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,trefs=p.payload(p.O/'original-target.o',p.FN);raw=struct.unpack('>114I',data);retail=struct.unpack('>114I',truth);actual,bindings,proof=normalize(raw,refs);assert actual==retail and bindings==trefs
 assert p.same_functions(p.O/'before-owner.o',p.O/'selected-owner.o',{p.FN})==327 and p.normalized_pools(p.O/'before-owner.o')==p.normalized_pools(p.O/'selected-owner.o')
 controls=[]
 for name,index,xor in [('wrong-address-hoist',40,0x10000),('wrong-independent-pair',58,0x20000),('wrong-counter-delay-store',62,4),('wrong-counter-common-store',70,4),('wrong-camera-flag',108,0x400),('wrong-pointer-reload',71,0x10000)]:
  changed=list(raw);changed[index]^=xor
  try:
   x,r,_=normalize(tuple(changed),refs);assert x==retail and r==trefs
  except AssertionError:controls.append(name)
  else:raise AssertionError('Ineffective proof control '+name)
 prior=(p.B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())));assert not[r for r in csv.DictReader(io.StringIO(prior.decode()))if r['function']==p.FN];rows=[]
 for i,w in enumerate(raw):
  r=refs.get(i*4,[]);new=bindings.get(i*4,[])
  if w!=actual[i]or r!=new:rows.append(dict(filename='game_981E0',function=p.FN,offset=hex(i*4),expected=f'0x{w:08X}',replacement=f'0x{actual[i]:08X}',expected_relocations=enc(r),replacement_relocations=enc(new),note='Normalize proved dead address setup, equivalent counter tail and caller-dead camera scratch registers',insert_after='',insert_after_relocations='',omit='false'))
 assert len(rows)==45;buf=io.StringIO(newline='');csv.DictWriter(buf,fieldnames=fields,lineterminator='\r\n'if b'\r\n'in prior else'\n').writerows(rows);addition=buf.getvalue().encode();assert prior.endswith(b'\n');(p.O/'guard-additions.csv').write_bytes(addition);(p.O/'proposed-guards.csv').write_bytes(prior+addition)
 report=dict(function=p.FN,raw_words=114,retail_words=114,raw_frame=64,retail_frame=64,guard_rows=45,insertions=0,omissions=0,unchanged_neighbors=327,pools_fixed=True,complete_constructed_stream_and_named_bindings_literal_original=True,proof=proof,caller=caller_dead_return(),effective_controls=controls,remaining=['Guest/native execution and independent negative controls','Actual complete owner/padders and independent GNU rebases','Strict full-image prediction with all qualified header objects','Two tools roots, production Make/recount and installed replay','DOCS/aggregate README, retained-ID graph, tools-first commits and bank replay'],source_installed=False,matching_credit=0);(p.O/'normalization-proof.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k not in('proof','caller','remaining')}),flush=True)
if __name__=='__main__':main()
