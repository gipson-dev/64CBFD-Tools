"""Complete prepared control-edge census and callback/helper o32 interface."""
import csv,hashlib,json,re,struct
from tools.experiments import game_actor_record_launch_15071fdc_compile as q
from tools.experiments.game_actor_record_launch_15071fdc_proof import effects,caller_dead_return,branch,dest
from tools.experiments.game_record_address_relocator_match import dependent_sections
def main():
 rom=(q.R/'conker/conker.us.bin').read_bytes();fp=json.loads((q.B/'fingerprints.json').read_text());assert hashlib.sha256(rom).hexdigest()==fp['inputs']['conker/conker.us.bin']
 words=struct.unpack('>114I',(q.O/'original-func_15071FDC.bin').read_bytes());edges=[];interior=[];calls=[];jumps=[]
 rows=list(csv.DictReader((q.B/'conker/retail_layout.us.txt').open()));rows=[r for r in rows if r['section']=='game']
 visited=set()
 for row in rows:
  lo=int(row['address'],16);hi=int(row['end'],16)
  for va in range(lo,hi,4):
   if va in visited:continue
   visited.add(va);w=struct.unpack_from('>I',rom,va-0x15000000+0x2d4b0)[0];op=w>>26
   target=None
   if op in(2,3):target=((va+4)&0xf0000000)|((w&0x3ffffff)<<2)
   elif op in(1,4,5,6,7,20,21,22,23)or op==17 and w>>21&31==8:target=va+4+4*(((w&65535)^32768)-32768)
   if target is not None and q.ENTRY<=target<q.ENTRY+456:
    hit=dict(source_function=row['function'],source_VA=hex(va),target_VA=hex(target),opcode=op)
    if row['function']!=q.FN:
     edges.append(hit)
     if target!=q.ENTRY:interior.append(hit)
     elif op==3:calls.append(hit)
     elif op==2:jumps.append(hit)
 assert not edges and not interior and not calls and not jumps,edges
 # Every instruction that reads an incoming GPR or FPR must first define it.
 # The only root inputs are the ABI stack pointer and return address. An
 # opaque helper may define every caller-clobbered result before continuation.
 work=[(0,frozenset((0,29,31)),frozenset())];seen=set();return_sites=set()
 def step(i,gr,fr):
  reads,writes,freads,fwrites,_,_=effects(words[i]);assert reads<=gr,(i,'incoming GPR consumed',reads-gr);assert freads<=fr,(i,'incoming FPR consumed',freads-fr)
  return gr|writes,fr|fwrites
 while work:
  i,gr,fr=work.pop()
  if(i,gr,fr)in seen:continue
  seen.add((i,gr,fr));assert 0<=i<114;w=words[i];gr,fr=step(i,gr,fr)
  if w>>26==0 and w&63==8:
   assert w>>21&31==31;step(i+1,gr,fr);return_sites.add(i);continue
  if w>>26==3:
   gr,fr=step(i+1,gr,fr);assert (((q.ENTRY+i*4+4)&0xf0000000)|((w&0x3ffffff)<<2))==0x1505e650
   gr=gr|frozenset((1,2,3,*range(4,16),24,25,31));fr=fr|frozenset(range(20));work.append((i+2,gr,fr));continue
  if branch(w):
   dg,df=step(i+1,gr,fr);work.append((dest(i,w),dg,df));work.append((i+2,gr,fr)if w>>26 in(20,21)else(i+2,dg,df))
  else:work.append((i+1,gr,fr))
 assert return_sites=={112}
 assert words[0]==0x27bdffc0 and words[1]==0xafbf0024 and words[89]==0xafa9002c
 stack=[]
 for i,w in enumerate(words):
  op=w>>26;rs=w>>21&31
  if op in(35,43,49,57)and rs==29:
   off=((w&65535)^32768)-32768;stack.append(dict(index=i,opcode=op,offset=off))
   assert off in(16,20,24,36,44)
 assert {r['offset']for r in stack}=={16,20,24,36,44}
 helper=q.B/'conker/asm/nonmatchings/game_83300/func_1505E650.s';text=helper.read_text();hw={int(a,16):int(w,16)for a,w in re.findall(r'/\*\s+[0-9A-F]+\s+([0-9A-F]+)\s+([0-9A-F]+)\s+\*/',text)}
 assert hw[0x1505e650]==0x27bdffb8 and hw[0x1505e654]==0xafa5004c and hw[0x1505e658]==0x44876000 and hw[0x1505e65c]==0x97a7004e and hw[0x1505e664]==0xafa60050
 assert [hw[a]for a in(0x1505e78c,0x1505e790,0x1505e794)]==[0xc7a60058,0xc7a8005c,0x8fb90060]
 source=(q.O/'selected-source.c').read_text();assert source.count('void func_15071FDC(void);')==1 and source.count('void func_15071FDC(void) {')==1
 assert 'void func_1505E650(struct127 *arg0, u16 arg1, f32 arg2, f32 arg3, f32 arg4, f32 arg5, s32 arg6);'in(q.B/'conker/include/functions.h').read_text()
 blob=(q.B/'conker/build/conker.us.elf').read_bytes();literals=[]
 for name,(sh,data)in dependent_sections(blob).items():
  if sh[2]&2 and not sh[2]&4:
   literals.extend((name,sh[3]+i)for i in range(0,len(data)-3,4)if struct.unpack_from('>I',data,i)[0]==q.ENTRY)
 assert literals==[('.game_data',0x80086574)] and 0x80086574==q.symbols()['D_800863FC']+94*4
 return q.report('actual-ABI-screen',dict(function=q.FN,signature='void(void)',incoming_argument_registers_unused=True,CFG_states=len(seen),complete_Game_control_edges_scanned=len(visited),external_interior_edges=interior,direct_JAL_entries=calls,direct_J_entries=jumps,allocated_noncode_entry_literals=[(n,hex(v))for n,v in literals],callback_index=94,return_contract=caller_dead_return(),frame=64,saved_RA_home=36,private_flag_home=44,seven_outgoing_homes=[0,4,8,12,16,20,24],callee_stack_argument_homes_verified_from_original=True,helper_signature='void(struct127 *,u16,f32,f32,f32,f32,s32)',source_installed=False,matching_credit=0))
if __name__=='__main__':main()
