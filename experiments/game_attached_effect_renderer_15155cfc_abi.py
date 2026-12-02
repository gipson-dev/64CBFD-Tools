"""Qualify type0x50's registered renderer, constructor and original helper bodies."""
from pathlib import Path
import csv,hashlib,json,shutil,struct
from tools.experiments import game_attached_effect_renderer_15155cfc_compile as r
from tools.experiments import game_attached_effect_renderer_15155cfc_packet as target_packet
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 target_packet.prepare()
 fp=json.loads((r.B/'fingerprints.json').read_bytes());extensions=[]
 for n in('conker/asm/data/22FF90.rodata.s','conker/src/game_1944C0.c','conker/src/game_71240.c','conker/src/game_75E60.c','conker/src/game_D5500.c'):
  assert n in fp['inputs']and sha(r.R/n)==sha(r.B/n)==fp['inputs'][n],n
 rom=(r.R/'conker/conker.us.bin').read_bytes();elf=(r.B/'conker/build/conker.us.elf').read_bytes();layout=list(csv.DictReader((r.B/'conker/retail_layout.us.txt').read_text().splitlines()))
 census=json.loads((r.O/'caller-census.json').read_bytes());assert census=={'direct_calls':[],'prepared_aligned_pointer_literal_offsets':['0x230fb0']}
 addr=0x8008B4A8+80*52+8;assert addr==0x8008C4F0 and struct.unpack_from('>I',rom,0x230FB0)[0]==struct.unpack_from('>I',elf,elf_slot_offset(elf,addr,4))[0]==0x15155CFC
 source=(r.B/'conker/src/game_1944C0.c').read_text();assert 'Gfx *(*draw)(Gfx *, void *, s16);'in source and source.count('output = draw(output, node, view);')==2
 helpers=[]
 for fn in('func_151674F8','func_15155780','func_15096934','func_15048A40','func_150489B0','func_15043D90'):
  row=next(x for x in layout if x['function']==fn);at,end=int(row['address'],0),int(row['end'],0);off=0x2D4B0+at-0x15000000;blob=rom[off:off+end-at]
  assert elf[elf_slot_offset(elf,at,len(blob)):][:len(blob)]==blob,(fn,'Frozen helper differs from retail')
  path=r.O/('original-'+fn+'.bin')
  if path.exists():assert path.read_bytes()==blob
  else:path.write_bytes(blob)
  helpers.append(dict(function=fn,words=len(blob)//4,SHA256=hashlib.sha256(blob).hexdigest(),frozen_production_equals_original=True))
 constructor=(r.B/'conker/src/game/generated_182C30.c').read_text();assert 'func_15167A68(0x50, 0, 0xA0, 1, selector, 1)'in constructor
 q=dict(function=r.FN,resource_type=80,descriptor_bytes=52,draw_slot_offset=8,callback_VA=hex(addr),callback_prepared_offset='0x230FB0',ABI='Gfx * (Gfx *, AttachedEffect15155CFC *, s16)',same_owner_pointer_and_returned_cursor_consumed=True,original_dispatcher_words=348,constructor_words=31,owner_bytes=160,matrix_offset=24,matrix_count=2,height_offset=152,current_original_helpers=helpers,additional_new_input_paths=extensions,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
