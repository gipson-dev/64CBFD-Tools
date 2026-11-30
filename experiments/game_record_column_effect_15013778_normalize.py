"""Derive one closed opening schedule without consuming retail words."""
from tools.experiments import game_record_column_effect_15013778_packet as target_packet
import csv,io,json,shutil,struct
from tools.experiments import game_record_column_effect_15013778_compile as m
O=m.O;B=m.B;FN=m.FN
def normalize(data,refs):
 w=list(struct.unpack('>125I',data));old=w[:];newrefs={p:list(v)for p,v in refs.items()}
 assert w[0]==0x27bdff38 and w[-3:]==[0x27bd00c8,0x03e00008,0]
 expected=[0x3c013f80,0x44814000,0x46802020,0x3c010000,0x44806000,0x27a40050,0x44076000,0x46000180,0xe7a600a8,0x860e0006,0xc7aa00a8,0x448e8000,0x460a4083,0xc4280000,0x3c010000,0xc42a0000,0x468084a0]
 assert w[8:25]==expected
 assert refs[44]==[('R_MIPS_HI16','D_80096640')]and refs[84]==[('R_MIPS_LO16','D_80096640')]
 assert refs[88]==[('R_MIPS_HI16','D_80096644')]and refs[92]==[('R_MIPS_LO16','D_80096644')]
 # Keep each producer before its consumer, the diameter store before reload,
 # and both coefficient HI/LO pairs intact. A0/A3 are not used until the call.
 order=[12,10,15,8,9,11,16,17,18,14,19,20,21,22,23,24,13]
 assert sorted(order)==list(range(8,25))and not any(v>>26 in(1,2,3,4,5,6,7,20,21,22,23)for v in w[8:25])
 for i in range(8,25):newrefs.pop(i*4,None)
 for out,src in zip(range(8,25),order):
  w[out]=old[src]
  if src*4 in refs:newrefs[out*4]=list(refs[src*4])
 assert sorted(v for rr in refs.values()for v in rr)==sorted(v for rr in newrefs.values()for v in rr)
 assert all(w[i]==old[i]and newrefs.get(4*i)==refs.get(4*i)for i in list(range(8))+list(range(25,125)))
 return struct.pack('>125I',*w),newrefs
