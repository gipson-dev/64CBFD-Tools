"""Complete original call census, void result liveness and recovered C ABI."""
import hashlib,json,re,struct
from tools.experiments import game_animated_quad_placement_15171d4c_compile as r
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def main():
 fp=json.loads((r.O/'caller-inputs.json').read_text());assert fp['consumer_HEAD']==json.loads((r.O/'anchor.json').read_text())['commits']['consumer']
 for n,d in fp['inputs'].items():assert hashlib.sha256((r.O/'caller-inputs'/n).read_bytes()).hexdigest()==d==hashlib.sha256((r.R/n).read_bytes()).hexdigest()
 pre=json.loads((r.O/'preliminary.json').read_text());rom=(r.R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((r.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];elf=(r.B/'conker/build/conker.us.elf').read_bytes();summaries=[];code={}
 for c in pre['callers']:
  path=r.O/'caller-inputs'/c['assembly'];text=path.read_text();body=text.split('glabel '+c['function']+'\n',1)[1].split('endlabel '+c['function'],1)[0]
  excerpt=(r.O/('original-caller-'+c['function']+'.s')).read_text();triples=lambda s:[tuple(int(x,16)for x in row)for row in re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',s)]
  rows=triples(body);assert rows==triples(excerpt)and len(rows)==c['words'];blob=struct.pack('>%dI'%len(rows),*[w for _,_,w in rows]);at=int(c['prepared'],0);assert blob==rom[at:at+len(blob)]and hashlib.sha256(blob).hexdigest()==c['SHA256'];code.update({va:w for _,va,w in rows})
  off=elf_slot_offset(elf,rows[0][1],len(blob));production=elf[off:off+len(blob)]==blob
  if c['function']=='func_1516A538':assert production
  summaries.append(dict(function=c['function'],words=len(rows),original_equals_prepared=True,complete_original_equals_production=production,production_is_stub=not production))
 jal=0x0d45c753;offsets=[i for i in range(0,len(rom)-3,4)if struct.unpack_from('>I',rom,i)[0]==jal]
 assert offsets==[int(x,0)for x in pre['original_census_JAL_offsets']]
 pointers=[i for i in range(0,len(rom)-3,4)if struct.unpack_from('>I',rom,i)[0]==0x15171d4c];assert pointers==[]
 assert code[0x150e4698]==0x1000002b and code[0x150e4748]==0x91020005
 assert 0x150e4698+4+((code[0x150e4698]&65535)<<2)==0x150e4748
 assert [code[p]for p in(0x150e4744,0x150e4748)]==[0x8fa8004c,0x91020005]
 assert [code[p]for p in(0x1516a638,0x1516a63c,0x1516a640,0x1516a644)]==[0x8fbf003c,0x27bd0050,0x03e00008,0]
 assert [code[p]for p in(0x151b9b54,0x151b9b58)]==[0x0d42b688,0]
 caller=(r.O/'caller-inputs/conker/src/game/generated_197120.c').read_text();declaration='void func_15171D4C(f32, f32, f32, s16, u16, u8, f32, s32, s32, s32, s32, s32, u8, s32);'
 assert declaration in caller and 'void func_1516A538(u8 *record)'in caller
 source=(r.O/'selected-source.c').read_text();before=(r.O/'before-source.c').read_text();a=source.index('extern u8 *D_8008CA4C[];');b=source.index('\nextern s32 D_800BE9E4;',a)
 assert source[:a]+before[before.index('s32 func_15171D4C()'):before.index('\nextern s32 D_800BE9E4;',before.index('s32 func_15171D4C()'))]+source[b:]==before
 assert 'void func_15171D4C(f32 x, f32 y, f32 z, s16 lifetime, u16 color,'in source and 'u8 slot,\n                   s32 context)'in source
 q=dict(function=r.FN,signature=declaration,exact_existing_fourteen_argument_void_type=True,source_only_replaces_target_stub=True,complete_direct_call_census=4,aligned_target_pointer_literals=0,callers=summaries,all_four_call_sites_ignore_target_result=True,result_liveness_evidence=['150E4690 branches to LBU V0','150E473C reloads V0 through LBU','1516A630 returns through existing void caller epilogue','151B9B4C immediately calls RNG and replaces V0'],caller_source_or_object_repair_required=False,GROUND_physical_word_is_LHU_but_existing_typed_provider_control_is_u8=True,opaque_helpers=['func_15171CA0','func_15172B20','func_1516972C'],source_installed=False,matching_credit=0)
 (r.O/'abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
