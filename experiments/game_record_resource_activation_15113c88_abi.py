"""Qualify the no-argument ignored-return caller and all four helper interfaces."""
import csv,hashlib,json,struct
from tools.experiments import game_record_resource_activation_15113c88_compile as r
from tools.experiments import game_record_resource_activation_15113c88_packet as target_packet
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 target_packet.prepare()
 fp=json.loads((r.B/'fingerprints.json').read_bytes());rom=(r.R/'conker/conker.us.bin').read_bytes();elf=(r.B/'conker/build/conker.us.elf').read_bytes();layout=list(csv.DictReader((r.B/'conker/retail_layout.us.txt').read_text().splitlines()))
 callsites=[hex(i)for i in range(0,len(rom)-3,4)if rom[i:i+4]==bytes.fromhex('0d444f22')];pointers=[hex(i)for i in range(0,len(rom)-3,4)if rom[i:i+4]==bytes.fromhex('15113c88')];assert callsites==['0x467e4']and not pointers
 caller=json.loads((r.O/'caller-abi-inputs.json').read_bytes());assert caller['ABI']=='void (void)'and caller['production_caller_all_slot_words_equal_ROM']and caller['original_caller_words']==185
 parent=(r.O/'original-func_15019130.bin').read_bytes();assert sha(r.O/'original-func_15019130.bin')==caller['original_caller_SHA256']
 assert struct.unpack_from('>5I',parent,0x15019334-0x15019130)==(0x0D444F22,0,0x3C0C800D,0x918CC2B0,0x11800003)
 old=(r.B/'conker/src/game_45B80.c').read_bytes();new=(r.O/'proposed-caller.c').read_bytes();assert new==old.replace(b's32 func_15113C88(void);',b'void func_15113C88(void);')
 helpers=[]
 for fn,abi,source,signature in(('func_150859AC','s32 (s16, s16)','conker/include/functions.h','s32 func_150859AC(s16 slot, s16 field);'),('func_15022B08','s32 (s32, s32)','conker/src/game/generated_49D30.c','s32 func_15022B08(s32 recordIndex, s32 category)'),('func_1510D970','void * (s32, void *, s32, s32, s32)','conker/src/game/generated_13AE20.c','void *func_1510D970(s32 kind, void *owner, s32 mode, s32 flags, s32 variant)'),('func_1516972C','void (struct102 *)','conker/include/functions.h','void func_1516972C(struct102 *arg0);')):
  assert sha(r.R/source)==fp['inputs'][source]and signature in(r.R/source).read_text(),source
  row=next(x for x in layout if x['function']==fn);a,e=int(row['address'],0),int(row['end'],0);offset=0x2D4B0+a-0x15000000;blob=rom[offset:offset+e-a];p=r.O/('original-'+fn+'.bin')
  if p.exists():assert p.read_bytes()==blob
  else:p.write_bytes(blob)
  at=elf_slot_offset(elf,a,e-a);helpers.append(dict(function=fn,ABI=abi,words=(e-a)//4,original_SHA256=sha(p),production_all_slot_words_equal_ROM=elf[at:at+e-a]==blob,source=source,source_SHA256=fp['inputs'][source]))
 assert all(x['production_all_slot_words_equal_ROM']for x in helpers)
 q=dict(function=r.FN,ABI='void (void)',no_incoming_argument_words=True,full_prepared_image_JAL_census=callsites,prepared_aligned_pointer_literal_offsets=pointers,original_caller='func_15019130',original_JAL='0x15019334',return_ignored_before_following_global_condition=True,original_caller_words=185,original_and_production_caller_all_words_equal=True,caller_local_prototype_repair_required_and_prepared=True,caller_proposal_SHA256=sha(r.O/'proposed-caller.c'),helpers=helpers,all_four_helpers_already_production_exact=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
