"""Qualify the observed actor argument and ignored return against original code."""
import hashlib,json,re,struct
from tools.experiments import game_actor_pivot_steering_1512d390_compile as r
from tools.experiments import game_actor_pivot_steering_1512d390_packet as target_packet
from tools.experiments.game_actor_classifier_candidates import sections
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def original(path,name):
 t=(r.B/path).read_text();h=re.search(r'glabel '+name+r'\s+(.*?)endlabel '+name,t,re.S);assert h
 rows=re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',h[1]);words=[int(w,16)for _,_,w in rows];blob=struct.pack('>%dI'%len(words),*words)
 at=int(rows[0][0],16);assert blob==(r.R/'conker/conker.us.bin').read_bytes()[at:at+len(blob)]
 (r.O/('replay-original-'+name+'.bin')).write_bytes(blob);return int(rows[0][1],16),words,blob
def main():
 target_packet.prepare()
 a=json.loads((r.O/'anchor.json').read_bytes());assert a['prepared_image_JAL_offsets']==['0x150464'] and not a['prepared_aligned_pointer_literals']
 start,caller,blob=original('conker/asm/nonmatchings/game_14FF90/func_15122C5C.s','func_15122C5C')
 i=(0x15122FB4-start)//4;assert caller[i:i+4]==[0x0d44b4e4,0x02002025,0x0d449565,0x02002025]
 provider,words,body=original('conker/asm/nonmatchings/game_BC430/func_1508EF80.s','func_1508EF80')
 base,game=sections(r.B/'conker/build/conker.us.elf')['.game'];assert game[provider-base:provider-base+len(body)]==body
 source=(r.O/'selected-source.c').read_text();assert 'void func_1512D390(u8 *actor)'in source and 'void func_1508EF80(f32 *, f32 *, f32, f32 *);'in source
 q=dict(function=r.FN,ABI='void (u8 *)',actor_argument_words=1,original_caller='func_15122C5C',original_caller_words=len(caller),original_call_window='15122FB4..15122FBC',actual_delay_slot_passes_saved_actor=True,following_call_ignores_V0=True,current_caller_remains_untouched_zero_return_placeholder=True,full_surrounding_caller_not_qualified=True,prepared_JAL_census=a['prepared_image_JAL_offsets'],aligned_pointer_literals=[],helper='func_1508EF80',helper_ABI='void (f32 *, f32 *, f32, f32 *)',helper_original_words=len(words),helper_complete_body_already_production_exact=True,helper_source_SHA256=sha(r.B/'conker/src/game_BC430.c'),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
