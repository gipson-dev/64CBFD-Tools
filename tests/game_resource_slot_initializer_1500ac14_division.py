"""Decode both actual arithmetic regions into canonical 32-bit expression trees."""
from pathlib import Path
from tools.experiments import game_resource_slot_initializer_1500ac14_packet as target_packet
import hashlib,json,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments import game_resource_slot_initializer_1500ac14_objects as objects
U=lambda v:v&0xffffffff
def add(a,b):
 if isinstance(a,int)and isinstance(b,int):return U(a+b)
 terms=[];constant=0
 for x in(a,b):
  values=x[1:]if isinstance(x,tuple)and x[0]=='add32'else(x,)
  for y in values:
   if isinstance(y,int):constant=U(constant+y)
   else:terms.append(y)
 terms.sort(key=repr)
 if constant:terms.append(constant)
 return terms[0]if len(terms)==1 else('add32',*terms)
def shl(a,n):return U(a<<n)if isinstance(a,int)else('shl32',a,n)
def low16(a):return a&65535 if isinstance(a,int)else('low16',a)
def region(ws,base,zero=False):
 divides=[i for i,w in enumerate(ws)if w>>26==0 and w&63==27];assert len(divides)==2
 first,second=divides;start=max(i for i,w in enumerate(ws[:first])if w>>26==9 and w>>21&31==0 and w>>16&31==1)
 stores=[i for i,w in enumerate(ws)if w>>26==41];assert len(stores)==2
 end=stores[-1]+1;r=[('unbound',i)for i in range(32)];r[0]=0;r[20]='offset'
 if base=='retail':r[3]='numerator';r[2]=0 if zero else'divisor';r[19]=add('offset',OUTPUT)
 else:r[4]='numerator';r[3]=0 if zero else'divisor'
 result=[];lo=hi=None;last_mflo=None;hazards=[]
 for i in range(start,end):
  w=ws[i];op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63;imm=((w&65535)^32768)-32768
  if op==15:r[rt]=U((w&65535)<<16)
  elif op==9:r[rt]=add(r[rs],imm)
  elif op==0 and fn==0:r[rd]=shl(r[rt],w>>6&31)
  elif op==0 and fn==33:r[rd]=add(r[rs],r[rt])
  elif op==0 and fn==27:
   if last_mflo is not None:assert i-last_mflo>=3;hazards.append(i-last_mflo-1)
   if r[rt]==0:assert zero and i==first;lo='undefined_quotient';hi='undefined_remainder'
   else:
    assert r[rt]==5 or r[rt]=='divisor'
    lo=('udiv32',r[rs],r[rt]);hi=('umod32',r[rs],r[rt])
  elif op==0 and fn==18:r[rd]=lo;last_mflo=i
  elif op==41:result.append((add(r[rs],imm),low16(r[rt])))
  else:raise AssertionError(('Unqualified arithmetic opcode',i,hex(w)))
  r[0]=0
 assert len(result)==2
 return dict(stores=result,HI=hi,LO=lo,hazard_separating_instructions=hazards,range=[start,end])

def main():
 global OUTPUT
 target_packet.prepare()
 objects.original();proofs=[]
 for OUTPUT in(0x7ff0,0x8000,0x8000fff0,0x800ddb80,0xfffffff0):
  symbols=dict(objects.SYMS,D_800DDB80=OUTPUT)
  original=objects.bound(O/'original-function.o',symbols);raw=objects.bound(O/'selected-owner.o',symbols)
  for zero in(False,True):
   a,b=region(original,'retail',zero),region(raw,'raw',zero)
   assert(a['stores'],a['HI'],a['LO'])==(b['stores'],b['HI'],b['LO']),('Symbolic mismatch',OUTPUT,zero,a,b)
   proofs.append(dict(output_base=OUTPUT,zero=zero,stores=a['stores'],HI=a['HI'],LO=a['LO'],retail_range=a['range'],raw_range=b['range']))
 OUTPUT=objects.SYMS['D_800DDB80'];raw=objects.bound(O/'selected-owner.o');original=objects.bound(O/'original-function.o');wanted=region(original,'retail')
 first=next(i for i,w in enumerate(raw)if w>>26==0 and w&63==27);shifts=[i for i,w in enumerate(raw)if w>>26==0 and w&63==0 and w>>6&31==6];assert len(shifts)==1
 controls={}
 for name,index,value in(('wrong-quotient-shift',shifts[0],raw[shifts[0]]^(3<<6)),('wrong-second-output-offset',max(i for i,w in enumerate(raw)if w>>26==41),raw[max(i for i,w in enumerate(raw)if w>>26==41)]+2),('swapped-first-divide-inputs',first,(raw[first]&~0x03ff0000)|((raw[first]>>16&31)<<21)|((raw[first]>>21&31)<<16))):
  bad=raw[:];bad[index]=value
  try:q=region(bad,'raw');rejected=(q['stores'],q['HI'],q['LO'])!=(wanted['stores'],wanted['HI'],wanted['LO'])
  except AssertionError:rejected=True
  assert rejected,name;controls[name]=index
 row=dict(arithmetic_region_only=True,closed_decoded_opcode_whitelist=True,canonical_32bit_expression_identity=True,all_nonzero_divisors_and_numerators=True,all32bit_undefined_zero_quotients=True,zero_result_not_assumed_hardware_constant=True,positive_and_zero_bindings=len(proofs),ordered_halfword_stores_equal=True,MFLO_to_DIVU_two_instruction_hazards_satisfied=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,manual='https://hack64.net/docs/VR43XX.pdf#page=417',manual_document='NEC U10504EJ7V0UMJ1 page417',proof_sha256=hashlib.sha256(json.dumps(proofs,sort_keys=True).encode()).hexdigest())
 (O/'division-proofs.json').write_text(json.dumps(proofs,indent=2)+'\n');(O/'division-proof.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
 return row

if __name__=="__main__":main()
