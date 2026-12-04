"""Literal image prediction from the closed predecessor, including two name cycles."""
import hashlib,struct
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_composite_preset_150b5a3c_image import headers
BEFORE='fee4d501a2fe8901166ea63322b6f4baae5472d27a38d5a555801bca90e486bf'
TRUTH='5eef8228d8c7ead12b8be5b88c273fe4e83e8df45d4d89889927e8d33659d42b'
FN='func_151C4644';ENTRY=0x151c4644;SIZE=476
GROUPS=((('D_800AAA80','D_800A1130','D_8009CC30'),('D_800A1130','D_8009CC30','D_800AAA80')),(('D_800AAA84','D_800A1134','D_8009CC34'),('D_800A1134','D_8009CC34','D_800AAA84')))
def predict(before,truth):
 if hashlib.sha256(before).hexdigest()!=BEFORE or hashlib.sha256(truth).hexdigest()!=TRUTH:raise ValueError('Timer emitter immutable image input changed')
 result=bytearray(before);at=elf_slot_offset(before,ENTRY,SIZE);result[at:at+SIZE]=truth;named={}
 for pos,name,fields,_ in symbol_rows(before):named.setdefault(name,[]).append((pos,fields))
 rows=named[FN];assert len(rows)==1 and rows[0][1][1:3]==(ENTRY,12);struct.pack_into('>I',result,rows[0][0]+8,SIZE)
 table=headers(before)['.strtab'];string_offset=table[4]
 for old,new in GROUPS:
  records=[named[n]for n in old];assert all(len(v)==1 for v in records)and set(old)==set(new)
  slots=[v[0][0]for v in records];fields={n:named[n][0][1]for n in old};start=fields[old[0]][0]
  assert slots==list(range(slots[0],slots[0]+16*len(slots),16));cursor=start
  for n in old:assert fields[n][0]==cursor;cursor+=len(n)+1
  assert before[string_offset+start:string_offset+cursor]==b''.join(n.encode()+b'\0'for n in old)
  end=cursor;cursor=start
  for slot,n in zip(slots,new):struct.pack_into('>IIIBBH',result,slot,cursor,*fields[n][1:]);cursor+=len(n)+1
  assert cursor==end;result[string_offset+start:string_offset+end]=b''.join(n.encode()+b'\0'for n in new)
 return bytes(result)
def check(before,actual,truth):
 if predict(before,truth)!=actual:raise ValueError('Timer emitter whole image contains an undeclared change')
