"""Qualify the original table entries, update walker and complete direct helpers."""
import csv,hashlib,json,re,struct
from tools.experiments import game_actor_lifetime_dispatch_151321d0_compile as r
from tools.experiments import game_actor_lifetime_dispatch_151321d0_packet as target_packet
from tools.experiments.game_actor_classifier_candidates import sections
from tools.patch_generated_slice_ld import load_game_data_layout
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 target_packet.prepare()
 a=json.loads((r.O/'anchor.json').read_bytes());assert a['prepared_image_JAL_offsets']==[] and a['prepared_aligned_pointer_literals']==['0x23047c','0x230e08'];rom=(r.C/'conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((r.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];gamebase,game=sections(r.B/'conker/build/conker.us.elf')['.game'];layout=list(csv.DictReader((r.B/'conker/retail_layout.us.txt').open()));helpers=[]
 for name,abi,words in (('func_151670C0','void (void), primary descriptor update walker',74),('func_1514672C','s32 (position *)',30),('func_1516972C','void (actor *)',28)):
  row=next(x for x in layout if x['function']==name);entry,end=int(row['address'],0),int(row['end'],0);at=entry-gamebase+0x2d4b0;blob=rom[at:at+end-entry];assert len(blob)==words*4 and game[entry-gamebase:end-gamebase]==blob,name;(r.O/('replay-original-'+name+'.bin')).write_bytes(blob);helpers.append(dict(function=name,ABI=abi,words=words,entry=hex(entry),prepared_offset=hex(at),original_SHA256=hashlib.sha256(blob).hexdigest(),complete_production_body_exact=True))
 caller=(r.O/'original-func_151670C0.bin').read_bytes();assert struct.unpack_from('>5I',caller,0x15167164-0x151670c0)==(0x8e590000,0x8e0d0008,0x02002025,0x0320f809,0xae2d0000);assert struct.unpack_from('>I',caller,0x15167178-0x151670c0)[0]==0x826e0000
 start,va,end,owners=load_game_data_layout(r.B/'conker');base,body=sections(r.B/'conker/build/conker.us.elf')['.game_data'];descriptor=0x8008b4a8;entries=[]
 for col,off in ((25,0x23047c),(72,0x230e08)):
  address=va+off-start;assert address==descriptor+col*52 and struct.unpack_from('>I',rom,off)[0]==int(a['entry'],0)
  assert body[address-base:address-base+4]==rom[off:off+4];entries.append(dict(column=col,descriptor_stride=52,callback_field=0,prepared_pointer_offset=hex(off),address=hex(address)))
 owner=next(x for x in owners if x['rom']==0x22ff90);begin=owner['address']-base;assert body[begin:begin+owner['end']-owner['address']]==rom[owner['rom']:owner['rom']+owner['end']-owner['address']]
 table_ranges=[]
 for name,addr,limit in (('D_800898B0',0x800898b0,25),('D_80089914',0x80089914,26),('D_8008997C',0x8008997c,3),('D_80089988',0x80089988,1)):
  at=start+addr-va;values=struct.unpack_from('>%dI'%limit,rom,at);assert body[addr-base:addr-base+4*limit]==rom[at:at+4*limit];table_ranges.append(dict(name=name,address=hex(addr),bounded_entries=limit,original_words=[hex(x)for x in values]))
 source=(r.O/'selected-source.c').read_text();assert 'void func_151321D0(u8 *actor)'in source and 'typedef void (*ActorRemovalCallback15F680)(u8 *);'in source
 q=dict(function=r.FN,ABI='void (u8 *)',actor_argument_words=1,primary_original_dispatcher='func_151670C0',complete_original_dispatcher_words=74,descriptor_base=hex(descriptor),descriptor_stride=52,target_callback_field=0,target_descriptor_entries=entries,both_columns_visited_by_original_101_column_two_row_walker=True,actual_JALR_passes_saved_actor_in_A0=True,actual_delay_saves_original_next_pointer=True,following_instructions_ignore_V0_and_reload_continuation=True,complete_original_dispatcher_and_direct_helpers_already_production_exact=True,helpers=helpers,callback_tables=table_ranges,callback_scope='First three callbacks return a full word tested for zero; fourth callback return is ignored. Native storage uses the recovered finite table extents; guest fixtures may overapproximate byte selectors with a larger valid callable backing table.',whole_descriptor_data_owner_equal_ROM=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
