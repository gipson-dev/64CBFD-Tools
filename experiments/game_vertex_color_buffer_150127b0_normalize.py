"""Closed C-derived role/schedule/address transformations, no retail-word replay.

The retail body is loaded only after the replacement stream is fully derived.
Each result word records its source C instruction or one address/coalescing
operation. No target instructions are selected from the comparison stream.
"""

from tools.experiments import game_vertex_color_buffer_150127b0_packet as target_packet
from dataclasses import dataclass,replace
import copy,hashlib,json,struct
from tools.experiments import game_vertex_color_buffer_150127b0_compile as m
O=m.O;FN=m.FN
@dataclass
class Node:
 w:int
 refs:list
 source:int
 label:int|None
 target:int|None=None
 reason:str='C instruction'
def registers(w,roles):
 op=w>>26
 if op in (2,3):return w
 if op==0:fields=(21,16,11)
 elif op in(1,6,7,22,23):fields=(21,)
 elif op==15:fields=(16,)
 else:
  assert op in(4,5,9,10,12,13,20,21,35,36,37,40,41,43),hex(w)
  fields=(21,16)
 for shift in fields:
  r=w>>shift&31
  if r in roles:w=(w&~(31<<shift))|(roles[r]<<shift)
 return w
def field(w,shift,value):return(w&~(31<<shift))|(value<<shift)
def change(n,w=None,refs=None,reason=None,label=True):
 return replace(n,w=n.w if w is None else w,refs=n.refs if refs is None else refs,reason=reason or n.reason,label=n.label if label else None)
def role(n,roles,reason):return change(n,registers(n.w,roles),reason=reason)
def derive():
 data,rr=m.payload(O/'semantic-owner.o',FN);raw=list(struct.unpack('>309I',data));nodes=[]
 for i,w in enumerate(raw):
  target=i+1+(((w&65535)^32768)-32768)if w>>26 in(4,5,6,7,20,21,22,23)else None
  nodes.append(Node(w,list(rr.get(4*i,[])),i,i,target))
 a=copy.deepcopy(nodes);swap={2:3,3:2}
 for i in range(16,53):a[i]=role(a[i],swap,'closed pre-allocation V0/V1 role swap')
 # Original public reset follows the complete save sequence. A3=0 is an
 # independent call argument; move its sole definition before the flag gate.
 out=a[:4]+a[7:16]+a[4:7]+[a[17],a[18],a[16],a[36]]+a[19:23]
 # The two independent count loads exchange issue order; sum dependencies stay.
 out +=[a[24],a[23],a[26],a[25]]+a[27:36]+a[37:66]
 assert len(out)==66
 # The flag value is V1 in both paths. The context reload's temporary is T1.
 for i in (66,69):a[i]=role(a[i],{2:3},'closed post-allocation flag role')
 out+=a[66:73]
 # Bound D_BE510+16 is the required alias D_BE520. Hoist the first-four
 # count-array address into the now-free S5; its loads remain in the loop.
 a[73]=role(a[73],{21:22},'closed table-end S5/S6 role')
 a[73]=change(a[73],refs=list(rr[8]),reason='equivalent pool-table end alias')
 a[74]=role(a[74],{21:22},'closed table-end S5/S6 role')
 a[74]=change(a[74],w=a[74].w&0xffff0000,refs=list(rr[12]),reason='equivalent pool-table end alias')
 count_hi=change(a[82],w=field(a[82].w,16,21),reason='hoisted count-array address HI16',label=False)
 count_lo=Node((9<<26)|(21<<21)|(21<<16),list(rr[89*4]),-1,None,reason='hoisted count-array address LO16 derived from count load')
 out +=[a[73],count_hi,count_lo,a[74],a[75],a[76]]
 # Fold per-iteration LUI/ADDU/LO-load into ADDU S5,index and an immediate-0
 # load. The count load precedes the output-pointer store; these fixed global
 # backing spans are distinct. Keep JAL/delay-store in the original schedule.
 a[78]=change(a[78],reason='count-address fold changes branch displacement')
 index=change(a[84],w=(21<<21)|(19<<16)|(8<<11)|33,refs=[],reason='count index uses hoisted S5')
 load=change(a[89],w=(35<<26)|(8<<21)|(5<<16),refs=[],reason='count load uses indexed T0 base')
 out +=a[77:82]+[index,a[83],load,a[85],a[86],a[88],a[87]]+a[90:95]
 out +=[role(a[95],{21:22},'closed table-end S5/S6 role'),a[96]]
 for i in (97,98,99):a[i]=role(a[i],{3:9,2:3},'closed context-temporary/flag roles')
 out+=a[97:100]
 # The actor offset loop has one closed rotation of ten caller-saved registers.
 temps=[8,9,10,11,12,13,14,15,24,25]
 rotate={r:temps[(i+2)%len(temps)]for i,r in enumerate(temps)}
 for i in range(100,151):a[i]=role(a[i],rotate,'closed actor-loop scratch rotation')
 for i in range(120,143):a[i]=role(a[i],swap,'closed actor-record V0/V1 roles')
 # Two short, closed scratch lifetimes exchange their pair assignments: the
 # record-address/count pair and the offsets-address/cursor pair. Neither
 # value survives its condition/store boundary.
 for i in range(123,126):a[i]=role(a[i],{14:15,15:14},'closed actor address/count scratch pair')
 for i in range(127,131):a[i]=role(a[i],{24:25,25:24},'closed actor offsets/cursor scratch pair')
 # The post-four-loop flag still occupies V1 up to the bit2 test.
 a[100]=role(a[100],{2:3},'closed bit2 flag role')
 out+=a[100:151]
 assert len(out)==152
 # Retain the group-count ADDRESS, never its value across effectful helpers.
 # S0 is dead after the actor scan and later becomes the descriptor pointer.
 group_hi=change(a[151],w=field(a[151].w,16,16),reason='group-count address retained in S0')
 group_lo=Node((9<<26)|(16<<21)|(16<<16),list(rr[158*4]),-1,None,reason='group-count LO16 derived from first group-count load')
 flag=role(a[153],{11:13,12:15},'closed bit4 context/flag roles')
 bit=role(a[155],{12:15,13:14},'closed bit4 mask role')
 gate=role(a[156],{13:14},'closed bit4 branch role')
 out +=[group_hi,group_lo,flag,a[152],a[154],bit,gate,a[157]]
 def group_load(i):
  w=field(a[i].w,21,16)&0xffff0000
  return change(a[i],w=w,refs=[],reason='fresh group count through retained address')
 tail_roles=dict(zip(temps,[10,11,12,13,15,14,25,24,8,9]))
 out +=[group_load(158),a[159],a[160],role(a[161],tail_roles,'closed group-size scratch role'),a[162],role(a[163],tail_roles,'closed group-size scratch role')]
 # Drop only redundant address LUIs; all three group-count LBU accesses remain.
 out +=[group_load(166),a[164],a[167],role(a[168],tail_roles,'closed zero-size scratch role'),a[169],role(a[170],tail_roles,'closed zero-size scratch role'),group_load(172)]
 assert len(out)==173
 out+=a[173:189]
 for i in range(189,288):a[i]=role(a[i],tail_roles,'closed descriptor/RGB-loop scratch cycle')
 # Split the descriptor's coalesced load into A0 followed by the branch-delay
 # copy. This consumes the existing NOP; neither frame nor word count changes.
 a[199]=change(a[199],w=field(a[199].w,16,4),reason='descriptor load into A0 before S0 coalescing copy')
 assert a[201].w==0
 a[201]=change(a[201],w=(4<<21)|(16<<11)|37,reason='descriptor A0-to-S0 coalescing copy in existing delay NOP')
 # S0's next-record increment and S2's slot increment are independent of the
 # count reload; preserve the original arrangement without moving memory ops.
 a[281],a[284]=a[284],a[281]
 out+=a[189:]
 assert len(out)==309
 labels={n.label:i for i,n in enumerate(out)if n.label is not None}
 assert set(range(309))-set(labels)=={82,165,171}
 for i,n in enumerate(out):
  if n.target is not None:
   assert n.target in labels,('lost branch target',n.source,n.target)
   displacement=labels[n.target]-i-1;assert -32768<=displacement<=32767
   n.w=(n.w&0xffff0000)|(displacement&65535)
 return raw,rr,out
def main():
 target_packet.prepare()
 raw,rr,out=derive();data=struct.pack('>309I',*(n.w for n in out));refs={4*i:n.refs for i,n in enumerate(out)if n.refs}
 special=dict(allocate_memory=0x10003c40,bzero=0x100226f0)
 syms={n:special[n]if n in special else int(n.rsplit('_',1)[1],16)for v in refs.values()for _,n in v}
 bound=m.bound_blob(data,refs,syms)
 # The replacement stream is complete before the oracle is loaded.
 truth=list(struct.unpack('>309I',(O/'original-function.bin').read_bytes()))
 different=[dict(index=i,offset=hex(4*i),derived=f'{a:08X}',retail=f'{b:08X}',source=out[i].source,reason=out[i].reason)for i,(a,b)in enumerate(zip(bound,truth))if a!=b]
 q=dict(raw_C_SHA256=hashlib.sha256((O/'semantic-source.c').read_bytes()).hexdigest(),raw_words=len(raw),derived_words=len(out),derived_matching_words=309-len(different),differences=different,derived_before_retail_comparison=True,retail_words_replayed=False,source_installed=target_packet.installed(),matching_credit=0)
 (O/'normalization-diagnostic.json').write_text(json.dumps(q,indent=2)+'\n');(O/'normalized-payload.bin').write_bytes(data);(O/'normalized.bin').write_bytes(struct.pack('>309I',*bound));(O/'normalized-relocations.json').write_text(json.dumps(refs,indent=2)+'\n')
 print(json.dumps({k:v for k,v in q.items()if k!='differences'}),flush=True);print(json.dumps(different[:25],indent=2),flush=True)
if __name__=='__main__':main()
