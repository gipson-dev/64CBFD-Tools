"""Freeze and verify original six-argument caller and exact RNG helper."""
import csv,hashlib,json,re,struct
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_compile as r
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_packet as target_packet
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 target_packet.prepare()
 rom=(r.R/'conker/conker.us.bin').read_bytes();elf=(r.B/'conker/build/conker.us.elf').read_bytes()
 layout=list(csv.DictReader((r.B/'conker/retail_layout.us.txt').read_text().splitlines()))
 symbols={n:f[1]for _,n,f,_ in r.symbol_rows(elf)if n};sizes={n:f[2]for _,n,f,_ in r.symbol_rows(elf)if n}
 calls=[]
 for row in layout:
  a,e=int(row['address'],0),int(row['end'],0)
  if row['section']!='game':continue
  offset=0x2D4B0+a-0x15000000
  for i,w in enumerate(struct.unpack('>%dI'%((e-a)//4),rom[offset:offset+e-a])):
   if w>>26==3 and (((a+4*i+4)&0xF0000000)|((w&0x3FFFFFF)<<2))==0x150B0A60:
    calls.append(dict(address=hex(a+4*i),function=row['function'],owner=row['filename']))
 assert calls==[dict(address='0x150b0f24',function='func_150B0D20',owner='generated_DDB60')],calls
 ptr=struct.pack('>I',0x150B0A60);literals=[hex(i)for i in range(0,len(rom)-3,4)if rom[i:i+4]==ptr];assert not literals,literals
 (r.O/'replay-caller-census.json').write_text(json.dumps(dict(direct_calls=calls,prepared_aligned_pointer_literal_offsets=literals),indent=2)+'\n')
 originals={}
 for fn,a,e in(('func_150B0D20',0x150B0D20,0x150B10F0),('func_150ADA68',0x150ADA68,0x150ADACC)):
  b=rom[0x2D4B0+a-0x15000000:0x2D4B0+e-0x15000000];p=r.O/('original-'+fn+'.bin');p.write_bytes(b)if not p.exists()else None;assert p.read_bytes()==b;originals[fn]=dict(words=len(b)//4,SHA256=sha(p))
  if fn=='func_150ADA68':assert elf[elf_slot_offset(elf,a,len(b)):elf_slot_offset(elf,a,len(b))+len(b)]==b
 parent=(r.O/'original-func_150B0D20.bin').read_bytes();start=0x150B0F10;window=struct.unpack_from('>9I',parent,start-0x150B0D20)
 assert window==(0x8FA40100,0x8FA500A4,0x02C03025,0x02E03825,0xAFB20010,0x0D42C298,0xAFBE0014,0x0D42B688,0x00000000),[hex(x)for x in window]
 assert struct.unpack_from('>I',rom,0x244330)[0]==struct.unpack_from('>I',elf,elf_slot_offset(elf,0x8009F870,4))[0]==0x3F360B61
 assert struct.unpack_from('>I',parent,0x150B0E2C-0x150B0D20)[0]==0xAFA30100
 assert struct.unpack_from('>I',parent,0x150B0E34-0x150B0D20)[0]==0xAFA400A4
 q=dict(function=r.FN,ABI='void (u8 *, u8 *, f32 *, f32 *, f32 *, s16 *)',six_o32_arguments=True,original_caller='func_150B0D20',JAL='0x150B0F24',caller_frame=264,caller_argument_homes=[256,164],caller_basis_registers=['S6','S7'],caller_position_register='S2',caller_heading_register='FP',position_size=12,heading_size=2,caller_return_ignored_before_next_JAL=True,production_caller_bytes=sizes['func_150B0D20'],production_caller_not_claimed_retail_exact=True,original_inputs=originals,production_RNG_all25words_exact=True,heading_constant='3F360B61',heading_constant_ROM='0x244330',heading_constant_VA='0x8009F870',RNG_state_VA=hex(symbols['D_800885B0']),RNG_scale_VA=hex(symbols['D_8009F740']),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)

 return q
