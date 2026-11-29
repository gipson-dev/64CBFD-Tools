"""Bound selected bytes and independent role normalization, without side effects."""
from pathlib import Path
from tools.experiments import game_actor_category_flags_15039cc8_packet as target_packet
import hashlib,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY,CALLER,SERVICE=0x15039cc8,0x150627d4,0x1503b840
SYMBOLS={n:int(n.rsplit('_',1)[1],16)for n in('D_800BE9B4','D_80097E7C','D_80098050','D_80084380')}
def normalize(raw):
 result=list(raw);assert len(result)==130
 for i in range(11,89):
  roles={5:6,6:5}if i<=25 else{3:6,5:3,6:5}if i>=28 else{}
  if not roles:continue
  w=result[i];op=w>>26;assert op in(0,4,5,6,9,12,13,15,20,21,35,36,37,40)
  fields=(21,16,11)if op==0 else(16,)if op==15 else(21,16)
  for shift in fields:
   r=(w>>shift)&31;w=(w&~(31<<shift))|(roles.get(r,r)<<shift)
  result[i]=w
 result[28],result[29]=result[29],result[28]
 return result
def programs():
 target_packet.prepare()
 selected=json.loads((O/'selected.json').read_bytes());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
 for name,key in [('selected-source.c','source_sha256'),('selected-owner.o','raw_owner_sha256'),('proposed-functions.h','functions_header_sha256'),('proposed-structs.h','structs_header_sha256')]:assert sha(O/name)==selected[key],name
 blob,refs=payload(O/'selected-owner.o','func_15039CC8');raw=bound_blob(blob,refs,SYMBOLS);original=list(struct.unpack('>130I',(O/'original-function.bin').read_bytes()));projected=normalize(raw);assert projected==original
 return original,raw,projected
