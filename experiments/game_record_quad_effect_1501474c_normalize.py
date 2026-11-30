"""Derive one closed factory-argument scheduling/register allocation block."""
from tools.experiments import game_record_quad_effect_1501474c_packet as target_packet
import csv,io,json,shutil,struct
from tools.experiments import game_record_quad_effect_1501474c_compile as m
O=m.O;B=m.B;FN=m.FN
def normalize(data,refs):
 words=list(struct.unpack('>261I',data));old=words[:]
 assert words[0]==0x27bdff50 and words[258]==0x27bd00b0
 assert(words[1],words[3])==(0xafb00030,0xafbf0034)
 a=225;b=247;block=words[a:b];assert not any(a*4<=p<b*4 for p in refs)
 # This straight-line block has no branches/calls. Its inputs are S0/SP,
 # F0/F8 and zero; outputs are A0..A3, packet-tail bytes and argument homes.
 # Snapshot each word's actual roles before giving the virtual values their
 # new registers. No retail bytes participate in this derivation.
 expected=[0x240c0040,0x240d00ff,0x2404012c,0x2405ffff,0x2406002c,0x2407ffff,
  0x46004102,0xe7a400a8,0x8e0a0018,0xa3aa00ac,0x8e090018,0x0009ca02,
  0xa3b900ad,0x8e080018,0x00085c02,0xa3ab00ae,0x8e0f0018,0xafa00020,
  0xafad001c,0x000f7602,0xa3ae00af,0xafac0018]
 assert block==expected
 # Move size/alpha initialization into the holes after each preceding packed
 # byte's final use. All four loads retain order; FP multiply/store, packet
 # byte stores and stack argument stores retain their original order.
 order=[2,3,4,5,6,7,8,9,10,0,11,12,13,1,14,15,16,17,18,19,20,21]
 assert sorted(order)==list(range(22));moved=[block[i]for i in order]
 # Destination/source roles for the four independent packed-word chains;
 # size reuses code0's dead register, alpha reuses code1's dead register.
 # Index roles are specified on the original operation, then located through
 # the permutation; shifts additionally follow the load value's new register.
 changes={8:{'rt':9},9:{'rt':9},10:{'rt':25},0:{'rt':9},11:{'rt':25,'rd':11},12:{'rt':11},13:{'rt':15},1:{'rt':25},14:{'rt':15,'rd':12},15:{'rt':12},16:{'rt':13},18:{'rt':25},19:{'rt':13,'rd':10},20:{'rt':10},21:{'rt':9}}
 for out,source in enumerate(order):
  w=moved[out]
  for field,value in changes.get(source,{}).items():
   shift={'rt':16,'rd':11}[field];w=(w&~(31<<shift))|(value<<shift)
  moved[out]=w
 words[a:b]=moved
 assert sum(x!=y for x,y in zip(old,words))==21
 assert refs[18*4]==[('R_MIPS_26','sinf')]and refs[25*4]==[('R_MIPS_26','cosf')]and refs[248*4]==[('R_MIPS_26','func_15149130')]
 return struct.pack('>261I',*words),dict(refs)
