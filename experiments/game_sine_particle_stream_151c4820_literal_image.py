"""Exact linked image prediction from the original bound stream payload."""
import hashlib,struct
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_composite_preset_150b5a3c_image import headers
BEFORE='8a7f31b0eed51fe9622f8b14792d060f683fa9b915f9792c2993f9660aa16d5e';TRUTH='ea91b643d713625327ad27a1a5d7f1977f2a820412f43fd53e611f7eea71518f'
ENTRY=0x151C4820;SIZE=656;FN='func_151C4820'
def predict(before,truth):
 if hashlib.sha256(before).hexdigest()!=BEFORE or hashlib.sha256(truth).hexdigest()!=TRUTH:raise ValueError('Immutable stream image input changed')
 result=bytearray(before);at=elf_slot_offset(before,ENTRY,SIZE);result[at:at+SIZE]=truth;rows=[(at,row)for at,name,row,_ in symbol_rows(before)if name==FN];assert len(rows)==1 and rows[0][1][1:3]==(ENTRY,12);struct.pack_into('>I',result,rows[0][0]+8,SIZE);return bytes(result)
def check(before,actual,truth):
 if predict(before,truth)!=actual:raise ValueError('Stream image contains an undeclared change')
