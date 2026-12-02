"""Original direct-call census, complete caller images and ignored return ABI."""
import hashlib,json,re,struct
from tools.experiments import game_actor_effect_sound_15138120_compile as r
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def words(text,fn):
 body=re.search(r'glabel '+fn+r'\s+(.*?)endlabel '+fn,text,re.S)[1]
 rows=[tuple(int(x,16)for x in hit)for hit in re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',body)]
 assert rows and all(b[0]==a[0]+4 and b[1]==a[1]+4 for a,b in zip(rows,rows[1:]));return rows
def main():
 rom=(r.R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((r.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
 elf=(r.B/'conker/build/conker.us.elf').read_bytes();rows=[]
 for fn,name,call,window in [('func_15138BC0','conker/asm/nonmatchings/game_161520/func_15138BC0.s',0x1660bc,0x15138c04),('func_15138C80','conker/asm/nonmatchings/game_161520/func_15138C80.s',0x166184,0x15138ccc),('func_15194B1C','conker/asm/1C1150.s',0x1c1ff0,0x15194b3c)]:
  rr=words((r.B/name).read_text(),fn);blob=struct.pack('>%dI'%len(rr),*[w for _,_,w in rr]);off,entry,_=rr[0]
  assert blob==rom[off:off+len(blob)];at=elf_slot_offset(elf,entry,len(blob));assert elf[at:at+len(blob)]==blob
  i=(call-off)//4;assert rr[i][2]==0x0d44e048 and rr[i+1][2] in (0x24060001,0x00003025)
  # Retail continuation overwrites/ignores V0 before any use of the target result.
  # BC0 reloads availability, C80 loads the surface pointer, 94B1C sets A1=1.
  nextwords=[w for _,_,w in rr[i+2:i+5]]
  assert all(not((w>>21&31)==2 or(w>>16&31)==2)for w in nextwords), (fn,nextwords)
  rows.append(dict(function=fn,entry=hex(entry),words=len(rr),prepared_offset=hex(off),call_offset=hex(call),window=hex(window),mode=1 if rr[i+1][2]==0x24060001 else 0,original_and_production_equal=True,original_SHA256=hashlib.sha256(blob).hexdigest()))
 anchor=json.loads((r.O/'anchor.json').read_bytes());assert anchor['prepared_image_JAL_offsets']==[x['call_offset']for x in rows] and not anchor['prepared_aligned_pointer_literals']
 q=dict(function=r.FN,signature='void (struct102 *, s32, u8)',caller_count=3,callers=rows,all_target_results_ignored=True,packet_size=60,packet_initialized_bytes=48,sound_arguments=12,submit_arguments=2,providers_opaque=True,source_installed=False,matching_credit=0)
 (r.O/'abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
