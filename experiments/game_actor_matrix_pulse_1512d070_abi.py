"""Audit all original callers and every complete helper body against production."""
import csv,hashlib,json,re,struct
from tools.experiments import game_actor_matrix_pulse_1512d070_compile as r
from tools.experiments import game_actor_matrix_pulse_1512d070_packet as target_packet
from tools.experiments.game_actor_classifier_candidates import sections
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def original(path,name):
 if name=='guMtxCatL':
  row=next(x for x in csv.DictReader((r.B/'conker/retail_layout.us.txt').open())if x['function']==name)
  entry,end=int(row['address'],0),int(row['end'],0);base,_=sections(r.B/'conker/build/conker.us.elf')['.game'];anchor=json.loads((r.O/'anchor.json').read_bytes())
  bias=int(anchor['prepared_offset'],0)-(int(anchor['entry'],0)-base);assert bias==0x2d4b0
  at=entry-base+bias;blob=(r.R/'conker/conker.us.bin').read_bytes()[at:at+end-entry];assert len(blob)==96
  (r.O/('replay-original-'+name+'.bin')).write_bytes(blob);return entry,blob
 text=(r.B/path).read_text();hit=re.search(r'glabel '+name+r'\s+(.*?)endlabel '+name,text,re.S);assert hit,name
 rows=re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',hit[1]);body=struct.pack('>%dI'%len(rows),*[int(w,16)for _,_,w in rows]);at=int(rows[0][0],16)
 assert body==(r.R/'conker/conker.us.bin').read_bytes()[at:at+len(body)];(r.O/('replay-original-'+name+'.bin')).write_bytes(body);return int(rows[0][1],16),body
def main():
 target_packet.prepare()
 a=json.loads((r.O/'anchor.json').read_bytes());assert a['prepared_image_JAL_offsets']==['0x159dec','0x159e58','0x15a44c'] and not a['prepared_aligned_pointer_literals']
 caller,body=original('conker/asm/159940.s','func_1512C490');sites=[0x1512c93c,0x1512c9a8,0x1512cf9c]
 for site in sites:assert struct.unpack_from('>2I',body,site-caller)==(0x0d44b41c,0x02002025)
 assert struct.unpack_from('>I',body,sites[0]-caller+8)[0]>>26==3
 assert struct.unpack_from('>I',body,sites[1]-caller+8)[0]>>26==4
 assert struct.unpack_from('>I',body,sites[2]-caller+8)[0]==0x8e0c002c
 gamebase,game=sections(r.B/'conker/build/conker.us.elf')['.game'];helpers=[]
 for fn,path,abi in (('func_150495B0','conker/asm/76A60.s','void (f32 *, f32, f32 *, f32, f32, f32)'),('guMtxIdentF','conker/asm/nonmatchings/libultra/gu/guMtxIdentF/guMtxIdentF.s','void (f32 [4][4])'),('func_150AD780','conker/asm/DAC30.s','f32 (f32), fallthrough into func_150AD78C'),('func_150AD78C','conker/asm/DAC30.s','f32 (f32), shared internal return label'),('guMtxF2L','conker/asm/nonmatchings/libultra/gu/guMtxF2L/guMtxF2L.s','void (f32 [4][4], Mtx *)'),('guMtxCatL','conker/asm/21D1B0.s','void (Mtx *, Mtx *, Mtx *)')):
  entry,blob=original(path,fn);assert game[entry-gamebase:entry-gamebase+len(blob)]==blob,fn
  helpers.append(dict(function=fn,ABI=abi,words=len(blob)//4,entry=hex(entry),original_SHA256=sha(r.O/('replay-original-'+fn+'.bin')),complete_body_production_exact=True))
 source=(r.O/'selected-source.c').read_text();assert 'void func_1512D070(u8 *actor)'in source and 'f32 func_150AD780(f32);'in source and 'f32 func_150AD78C(f32);'in source
 q=dict(function=r.FN,ABI='void (u8 *)',actor_argument_words=1,original_parent='func_1512C490',original_parent_words=len(body)//4,original_caller_sites=list(map(hex,sites)),all_three_JAL_delays_pass_saved_actor=True,observed_following_instructions_do_not_consume_V0=True,current_parent_remains_untouched_placeholder=True,complete_surrounding_parent_not_qualified=True,prepared_image_JAL_census=a['prepared_image_JAL_offsets'],aligned_pointer_literals=[],helpers=helpers,all_six_complete_helper_bodies_already_production_exact=True,trig_fallthrough_and_shared_return_recorded=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
