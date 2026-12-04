"""Audit every raw nontext allocated section, including all .reginfo fields."""
import json,struct
from tools.experiments import game_sine_particle_stream_151c4820_match as p
from tools.experiments.game_player_status_accessor_match import alloc_pools
def checked():
 a=alloc_pools(p.O/'before.o');b=alloc_pools(p.O/'selected-owner.o');z=alloc_pools(p.O/'original-target.o');assert{k:v for k,v in a.items()if k!='.reginfo'}=={k:v for k,v in b.items()if k!='.reginfo'}
 old,new=a['.reginfo'],b['.reginfo'];assert old[:4]==new[:4]and old[5]==new[5]==();x,y,t=[struct.unpack('>6I',v[4])for v in(old,new,z['.reginfo'])]
 assert x==(0xa303fffe,0,0xffff5fd5,0,0,0x7ff0)and y==(0xa31ffffe,0,0xfffffffd,0,0,0x7ff0)
 assert x[0]|t[0]==y[0]and x[0]^y[0]==sum(1<<r for r in(18,19,20))
 assert x[1]==y[1]and x[3:]==y[3:]and x[2]^y[2]==0xa028 and not t[2]&0xa028
 used=set();raw,_=p.payload(p.O/'selected-owner.o',p.FN)
 for(w,)in struct.iter_unpack('>I',raw):
  op=w>>26;fmt=(w>>21)&31;rt=(w>>16)&31;fs=(w>>11)&31;fd=(w>>6)&31
  if op in(49,57):used.add(rt)
  elif op in(53,61):used.update((rt,rt+1))
  elif op==17:
   if fmt in(0,4):used.add(fs)
   elif fmt==16:used.update((rt,fs));used.update(()if w&63==60 else(fd,))
   elif fmt==17:raise AssertionError('Unexpected double arithmetic')
 assert not used&{3,5,13,15};return a,b
def main():
 a,b=checked();report=dict(function=p.FN,all_other_raw_nontext_allocatable_sections_and_bindings_fixed=True,before_reginfo_words=[hex(w)for w in struct.unpack('>6I',a['.reginfo'][4])],selected_reginfo_words=[hex(w)for w in struct.unpack('>6I',b['.reginfo'][4])],new_GPR_mask_bits_match_original_S2_S3_S4=True,only_additional_CP1_bits_are_unexecuted_caller_saved_F3_F5_F13_F15=True,all_other_metadata_fields_fixed=True,complete_padded_metadata_equal_original_substitution=True,sections=sorted(a),source_installed=p.SOURCE_INSTALLED,matching_credit=0);(p.O/'raw-metadata.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
