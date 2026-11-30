"""Derive coefficient load scheduling and the closed child-loop induction tail."""
from tools.experiments import game_record_six_part_effect_15014b60_packet as target_packet
import csv,io,json,shutil,struct
from tools.experiments import game_record_six_part_effect_15014b60_compile as m
O=m.O;B=m.B;FN=m.FN
def normalize(data,refs):
 w=list(struct.unpack('>259I',data));old=w[:];newrefs={p:list(v)for p,v in refs.items()}
 assert w[0]==0x27bdff28 and w[-1]==0x27bd00d8
 assert [w[i]for i in(1,3,4,5)]==[0xafb30044,0xafbf005c,0xafbe0058,0xafb70054]
 expected=[0x3c014f80,0x00007012,0x31cfffff,0x448f5000,0x05e10004,0x468051a0,0x44818000,0,0x46103180,0x3c010000,0xc4320000,0x3c0143b4,0x44814000,0x46123102,0x3c010000,0xc4200000,0x3c010000,0xc4220000]
 assert w[79:97]==expected
 assert refs[88*4]==[('R_MIPS_HI16','D_800966A8')]and refs[89*4]==[('R_MIPS_LO16','D_800966A8')]
 assert refs[93*4]==[('R_MIPS_HI16','D_800966A0')]and refs[94*4]==[('R_MIPS_LO16','D_800966A0')]
 assert refs[95*4]==[('R_MIPS_HI16','D_800966A4')]and refs[96*4]==[('R_MIPS_LO16','D_800966A4')]
 # Hoist the two independent coefficient loads before the unsigned conversion.
 # Their F0/F2 destinations are not used until after this block. The signed
 # correction path retains its 2^32 AT constant and internal branch target.
 order=list(range(93,97))+list(range(79,93));assert sorted(order)==list(range(79,97))
 for i in range(79,97):newrefs.pop(i*4,None)
 for out,source in zip(range(79,97),order):
  w[out]=old[source]
  if source*4 in refs:newrefs[out*4]=list(refs[source*4])
 assert [i for i in range(79,97)if old[i]>>26==1]==[83]and [i for i in range(79,97)if w[i]>>26==1]==[87]
 assert 83+1+(old[83]&65535)==88 and 87+1+(w[87]&65535)==92
 assert old[81]>>26==12 and old[81]&65535==65535 and w[85]==old[81]
 assert w[211:216]==[0x26100001,0x2a010006,0x26310004,0x1420ffd2,0xae220020]
 assert not any(i*4 in refs for i in range(211,216))
 # Commit the returned child handle before advancing its slot. Moving the
 # pointer increment to the delay slot requires +4 on the earlier store.
 w[211:216]=[old[215]+4,old[211],old[212],old[214],old[213]]
 assert sum(a!=b or refs.get(i*4)!=newrefs.get(i*4)for i,(a,b)in enumerate(zip(old,w)))==22
 return struct.pack('>259I',*w),newrefs
