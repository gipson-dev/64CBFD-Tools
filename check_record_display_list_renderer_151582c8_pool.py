"""Reject changed record-renderer owner code or literals before discarding its pool."""
import argparse,hashlib,json
from pathlib import Path
if __package__:
 from .check_rate_driven_emitter_150e9e34_pool import _sections
 from .pad_generated_object import parse_object
else:
 from check_rate_driven_emitter_150e9e34_pool import _sections
 from pad_generated_object import parse_object
# Moving the matrix workspace to SP+0x18 changes 22 stack offsets.
# Pin the complete alternate owner and its only changed function together.
DIRECT_MATRIX_TEXT_SHA256='e35bf4e198a9a862343c6d4cb29b3a42eb662893875c1933cd5347ed645a2f10'
DIRECT_MATRIX_BODY_SHA256='b3065f98921687f79865363fd2853b554a15de9167664ad04f436d5cfbe785a5'
# The timer variant includes the direct matrix and changes only the flag
# spill and reload in func_15158224 at +0x64 and +0x74.
DIRECT_TIMER_TEXT_SHA256='b29c8bdd081276d301cf356ac31b39ee8bfb94b899d2c51526e7f7cc2569162b'
DIRECT_TIMER_BODY_SHA256='27ae01e176a58ab1f63f11a87173c0fb09371ab552607758b29033c22a7e7dd6'
# The direct selection callback fills one extra word before the remaining
# compact functions. The padded addresses and literal pool stay fixed.
DIRECT_SELECTION_TEXT_SHA256='32f76fb4d6b249098624b7cd573542f3091faf23cb279681cce4785773ac514e'
DIRECT_SELECTION_BODY_SHA256='f6f19275e72e485804598ba595d662c7522ed0f876312a865749ff013dad34e5'
# The alternate flag forwarding wrapper now emits its ten scheduled words
# directly. All other compact bodies, relocations and literals stay fixed.
DIRECT_FORWARD_TEXT_SHA256='7dc83dc106b91bfb81d00b1f1ff3a0a04fe1cf40d25494e18f01f26045f6b5fe'
DIRECT_FORWARD_BODY_SHA256='302eb6d26c384f249d44770a5f2e618683339f85de1df60e4824874caf4cc3fc'
# Direct class-mask dispatch preserves all compact offsets and bindings.
DIRECT_CLASSES_TEXT_SHA256='2d8e852feb7b057ef8b0904840c4ed8e07dffca9979c563cfe3b9c4bfc49d34d'
DIRECT_CLASSES_BODY_SHA256='c99bc7ded1c5eb558f73c16d11527fb735725c0e82a76555e99f7c15706ba83f'
# The direct actor classifier changes nine words in func_151592B8 only.
DIRECT_ACTOR_TEXT_SHA256='856a49dc07b4db4e22c55a82cbc37502f34720a117303a64d9ea2cf4bd24f3fd'
DIRECT_ACTOR_BODY_SHA256='72a349a69a64515e153ebab13f6ad2587705291c900ed164fa02778f0a7f3979'
# The phase motion callback moves only the step-size low relocation by one word.
DIRECT_PHASE_TEXT_SHA256='8c57c3d44b107a77f123ab6e4edcc15813d5f90a1904632067fd1ba31683048b'
DIRECT_PHASE_BODY_SHA256='90afbc94ccb8b255be379a66de011ed0d5f04a01fb454eec79042ba659c1d48f'
# The position classifier occupies one more compact word. All subsequent
# functions and their relocations move together into trailing alignment.
DIRECT_POSITION_TEXT_SHA256='60fb747618dea5a51a05155e81dcb4b583e3e2e9310534a1e6a80c95bbe88a18'
DIRECT_POSITION_BODY_SHA256='8676af640e21d085de785f26264d34916e066fd5e94c6b0e763c9e9bd664fc8c'
# The direct factory changes only 23 words in func_15158BD0. It keeps
# the position profile's function extents, relocations and literal pool.
DIRECT_FACTORY_TEXT_SHA256='5a8ac1042d7cf6d94d56d8a762950b916beba20665b2f98c89a750eeb0cafcc4'
DIRECT_FACTORY_BODY_SHA256='cd4a2b01f289a42102291a2a4fcf763ee5e95cf5bb84c428e007ce954c156ee3'
# The height test changes only the comparison operands at offset 0x44.
DIRECT_HEIGHT_TEXT_SHA256='22af0ca6f93317efbee806e4c85dba5b77d22d3215064cd19361b9e6598d51a4'
DIRECT_HEIGHT_BODY_SHA256='bbb7030c5136cecb6a0400378296cdb618921d925bd00247cd8b1d89bc2520c1'
# The effect constructor advances the cursor before its delay-slot store.
# Only func_151580B0 offsets 0xA4 and 0xAC differ from the height profile.
DIRECT_EFFECT_TEXT_SHA256='09ed379cc20b8165d2846011aa63c2828e4fb3e4bc8acc60093486e43301f8fc'
DIRECT_EFFECT_BODY_SHA256='44343b42d705e4e240849df983b797829d436e6c9f57eaa65bcf1d609b502a12'
# The direct selector removes ten shift masks. All later compact functions
# and their relocation sites move back 40 bytes before retail padding.
DIRECT_SELECTOR_TEXT_SHA256='cc2621f7f4f54cafa4d669967f89dc830b49682fe0f76fff71c139f7c7385a6b'
DIRECT_SELECTOR_BODY_SHA256='b68c08768b8d28092f0281a08c7df98f2519e141603711761a39815e9d8e471e'
# Splitting the texture mask changes only the record renderer's instructions.
TEXTURE_TEXT_SHA256='c7a2cec3cd93447c9d6d66d740824f3f306060798a3b62e6eb76ef2887225678'
TEXTURE_BODY_SHA256='2d61f0a173c9b8c73716d5c7db439eaa8be4633d14251afe1ae799de6df81213'
# Paired mode indexing removes the last ten register and load-order guards.
PAIRED_TEXTURE_TEXT_SHA256='4ea07d681b71d8d684f1ddc136831ec6fae707bf744b9da1b7ccda89999236a2'
PAIRED_TEXTURE_BODY_SHA256='5b992fb73e0890a3532a21326221ec10f5a920c378fc00145e07720af25c601c'
# The paired oscillator changes only seven register allocation words.
OSCILLATION_TEXT_SHA256='21b00131bcdab6ad1dc79060235a46a16c28a0cfc1ec90f3132f4ab620802340'
OSCILLATION_BODY_SHA256='04e654d9fb7bacafbeffa9bef2533093237b42bea90a61caf3086e277eb65661'
# The final function has its own 12-byte retail pool at D_800A6414.
SPLIT_TEXT_SHA256='58f028f22ff75ac912baa1a855dcf3ae28a448c48173c8f665604f607852d07e'
EMITTER_TEXT_SHA256='d61e6b2c4555a961f5c948fbb1b104cdcc757d365c34f32ad6370109a1f585e3'
# Selection swap uses one branch-operand guard. All extents and pool sites stay fixed.
PAIR_EVENT_TEXT_SHA256='08ee3ba232553e0bd2288f4dea1d28c071ea61368ebff5a0b32b1404a264faef'
PAIR_EVENT_BODY_SHA256='df4dae85ff10625c28eb7c8aff330dcecd89ccb7accc443698aa191257ddd13b'
DIRECT_PAYLOAD_TEXT_SHA256='af3dad35d1d12aee27c414eebc6624ab752eaee68b0df3849b7a1173ec200e08'
DIRECT_PAYLOAD_BODY_SHA256='25bf4d8bc9b5845409f9e3caa5cd91b4fc04556db260e99f593deb54b6050c5c'
DIRECT_CONTACT_TEXT_SHA256='4708662bb397e4f4d7e7b610e97365342e5bae6fc6b628bd846311b07d04a51e'
DIRECT_CONTACT_BODY_SHA256='4e566220a02c306975d09dd34e26580dd4bf6c66cbf148e0667e2b89b23c4835'
MOTION_TEXT_SHA256='6364eadecb89d0284735fb3973cb91a0611f4abd20949d84e5fb109165375300'
MOTION_BODY_SHA256='51f3b4f78f5c940dcd2b0e1fe6c5c2de5b594b8c4990bed9bd6705ac74b9657b'
DIRECT_MOTION_TEXT_SHA256='8b11652d9a7ead60055d8c43db39f470a1b921cf2e666327fcf64644e9a48ee3'
DIRECT_MOTION_BODY_SHA256='14c7ec32bf70786858659f1325dc75cb6883952b2251dd2b177152314f576686'
# Unsigned endpoint comparisons change only the BNEL at func_15158FA4 + 0x80.
DIRECT_PAIR_TEXT_SHA256='7acd1799198ee40b248f6900794a29537cfecd1b4953d8bb4344a8e900bdfa37'
DIRECT_PAIR_BODY_SHA256='4cd2d053c8e126615ee584fce43ba26a6c2c3886f05cbc6d34c76f94404d5ac2'
DIRECT_MOTION_PROFILES=(DIRECT_MOTION_TEXT_SHA256,DIRECT_PAIR_TEXT_SHA256)
CONTACT_PROFILES=(DIRECT_CONTACT_TEXT_SHA256,MOTION_TEXT_SHA256,*DIRECT_MOTION_PROFILES)
PAYLOAD_PROFILES=(DIRECT_PAYLOAD_TEXT_SHA256,*CONTACT_PROFILES)
SPLIT_PROFILES=(SPLIT_TEXT_SHA256,PAIR_EVENT_TEXT_SHA256,*PAYLOAD_PROFILES)
SELECTOR_PROFILES=(*SPLIT_PROFILES,DIRECT_SELECTOR_TEXT_SHA256,TEXTURE_TEXT_SHA256,PAIRED_TEXTURE_TEXT_SHA256,OSCILLATION_TEXT_SHA256)
EFFECT_PROFILES=(DIRECT_EFFECT_TEXT_SHA256,*SELECTOR_PROFILES)
HEIGHT_PROFILES=(DIRECT_HEIGHT_TEXT_SHA256,*EFFECT_PROFILES)
POSITION_PROFILES=(DIRECT_POSITION_TEXT_SHA256,DIRECT_FACTORY_TEXT_SHA256,*HEIGHT_PROFILES)
NAME='func_151582C8'
MANIFEST='game_record_display_list_renderer_151582c8_manifest.json'
LITERALS=bytes.fromhex('40C90FDB3A83126F3C23D70A45CE2000451620003DCCCCCD3E19999A3E19999A3DA3D70A3DCCCCCD3E19999A00000000')
def check_pool(path,expected):
 path=Path(path);data=path.read_bytes();ss,chunk=_sections(data)
 pools=[(i,s)for i,n,s in ss if n=='.rodata']
 if len(pools)!=1:raise ValueError('Expected exactly one literal pool')
 index,pool=pools[0]
 if pool[1:3]!=(1,2)or pool[5]!=len(expected) or chunk(pool[4],pool[5])!=expected:raise ValueError('Literal bits, order, flags or extent changed')
 if any(s[1]in(4,9)and s[7]==index and s[5]for _,_,s in ss):raise ValueError('Literal pool owns relocations')
 if any(s[2]&2 and s[5]and n not in('.text','.rodata','.reginfo')for _,n,s in ss):raise ValueError('Unexpected allocated owner data')
def verify(path,manifest=None,*,emitter=None):
 path=Path(path)
 text,functions,refs=parse_object(path)
 digest=hashlib.sha256(text).hexdigest()
 split=manifest is None and len(functions)==36 and 'func_1515AB88' not in functions
 if split and digest not in SPLIT_PROFILES:raise ValueError('Complete owner text changed')
 check_pool(path,LITERALS[:32] if split else LITERALS)
 if not split and emitter is not None:raise ValueError('Unexpected emitter object')
 m=json.loads(Path(manifest or Path(__file__).parent/'experiments'/MANIFEST).read_bytes())
 if manifest is None and digest in (DIRECT_MATRIX_TEXT_SHA256,DIRECT_TIMER_TEXT_SHA256,DIRECT_SELECTION_TEXT_SHA256,DIRECT_FORWARD_TEXT_SHA256,DIRECT_CLASSES_TEXT_SHA256,DIRECT_ACTOR_TEXT_SHA256,DIRECT_PHASE_TEXT_SHA256,*POSITION_PROFILES):
  m['raw_text_sha256']=digest
  if digest in (DIRECT_ACTOR_TEXT_SHA256,DIRECT_PHASE_TEXT_SHA256,*POSITION_PROFILES):
   m['raw_owner_functions']['func_151592B8']['sha256']=DIRECT_ACTOR_BODY_SHA256
  if digest in (DIRECT_CLASSES_TEXT_SHA256,DIRECT_ACTOR_TEXT_SHA256,DIRECT_PHASE_TEXT_SHA256,*POSITION_PROFILES):
   m['raw_owner_functions']['func_15158D2C']['sha256']=DIRECT_CLASSES_BODY_SHA256
  if digest in (DIRECT_FORWARD_TEXT_SHA256,DIRECT_CLASSES_TEXT_SHA256,DIRECT_ACTOR_TEXT_SHA256,DIRECT_PHASE_TEXT_SHA256,*POSITION_PROFILES):
   m['raw_owner_functions']['func_151581D8']['sha256']=DIRECT_FORWARD_BODY_SHA256
  if digest in (DIRECT_SELECTION_TEXT_SHA256,DIRECT_FORWARD_TEXT_SHA256,DIRECT_CLASSES_TEXT_SHA256,DIRECT_ACTOR_TEXT_SHA256,DIRECT_PHASE_TEXT_SHA256,*POSITION_PROFILES):
   selection=m['raw_owner_functions']['func_15158B3C']
   boundary=selection['value']+selection['size']
   selection.update(size=148,sha256=DIRECT_SELECTION_BODY_SHA256)
   for f in m['raw_owner_functions'].values():
    if f['value']>=boundary:f['value']+=4
   for table in ('raw_text_relocations','raw_literal_relocations'):
    m[table]={str(int(k)+4 if int(k)>=boundary else int(k)):v for k,v in m[table].items()}
  if digest in (DIRECT_TIMER_TEXT_SHA256,DIRECT_SELECTION_TEXT_SHA256,DIRECT_FORWARD_TEXT_SHA256,DIRECT_CLASSES_TEXT_SHA256,DIRECT_ACTOR_TEXT_SHA256,DIRECT_PHASE_TEXT_SHA256,*POSITION_PROFILES):
   m['raw_owner_functions']['func_15158224']['sha256']=DIRECT_TIMER_BODY_SHA256
  m['raw_owner_functions']['func_15158920']['sha256']=DIRECT_MATRIX_BODY_SHA256
  if digest in (DIRECT_PHASE_TEXT_SHA256,*POSITION_PROFILES):
   m['raw_owner_functions']['func_1515A11C']['sha256']=DIRECT_PHASE_BODY_SHA256
   m['raw_text_relocations']['8512']=m['raw_text_relocations'].pop('8508')
  if digest in EFFECT_PROFILES:
   m['raw_owner_functions']['func_151580B0']['sha256']=DIRECT_EFFECT_BODY_SHA256
  if digest in HEIGHT_PROFILES:
   m['raw_owner_functions']['func_15159084']['sha256']=DIRECT_HEIGHT_BODY_SHA256
  if digest in (DIRECT_FACTORY_TEXT_SHA256,*HEIGHT_PROFILES):
   m['raw_owner_functions']['func_15158BD0']['sha256']=DIRECT_FACTORY_BODY_SHA256
  if digest in POSITION_PROFILES:
   position=m['raw_owner_functions']['func_15159230']
   boundary=position['value']+position['size']
   position.update(size=136,sha256=DIRECT_POSITION_BODY_SHA256)
   for f in m['raw_owner_functions'].values():
    if f['value']>=boundary:f['value']+=4
   for table in ('raw_text_relocations','raw_literal_relocations'):
    m[table]={str(int(k)+4 if int(k)>=boundary else int(k)):v for k,v in m[table].items()}
  if digest==TEXTURE_TEXT_SHA256:
   m['raw_owner_functions'][NAME]['sha256']=TEXTURE_BODY_SHA256
  if digest==OSCILLATION_TEXT_SHA256:
   m['raw_owner_functions']['func_1515AB88']['sha256']=OSCILLATION_BODY_SHA256
  if digest in (PAIRED_TEXTURE_TEXT_SHA256,OSCILLATION_TEXT_SHA256,*SPLIT_PROFILES):
   m['raw_owner_functions'][NAME]['sha256']=PAIRED_TEXTURE_BODY_SHA256
  if digest in PAYLOAD_PROFILES:
   m['raw_owner_functions']['func_1515AA84']['sha256']=DIRECT_PAYLOAD_BODY_SHA256
  if digest in (PAIR_EVENT_TEXT_SHA256,*PAYLOAD_PROFILES):
   m['raw_owner_functions']['func_15158FA4']['sha256']=(
    DIRECT_PAIR_BODY_SHA256 if digest==DIRECT_PAIR_TEXT_SHA256 else PAIR_EVENT_BODY_SHA256)
  if digest in SELECTOR_PROFILES:
   selector=m['raw_owner_functions']['func_1515942C']
   boundary=selector['value']+selector['size']
   selector.update(size=360,sha256=DIRECT_SELECTOR_BODY_SHA256)
   for f in m['raw_owner_functions'].values():
    if f['value']>=boundary:f['value']-=40
   for table in ('raw_text_relocations','raw_literal_relocations'):
    m[table]={str(int(k)-40 if int(k)>=boundary else int(k)):v for k,v in m[table].items()}
 if split:
  # Split the historical relocation inventory at the original emitter boundary.
  tail=m['raw_owner_functions'].pop('func_1515AB88')
  start=tail['value']
  if (start,tail['size'])!=(10948,1028):raise ValueError('Unexpected emitter extent')
  expected={int(k)-start:v for k,v in m['raw_text_relocations'].items() if int(k)>=start}
  for table in ('raw_text_relocations','raw_literal_relocations'):
   m[table]={k:v for k,v in m[table].items() if int(k)<start}
  if emitter is not None:
   check_pool(emitter,LITERALS[32:])
   code,entries,sites=parse_object(emitter)
   if set(entries)!={'func_1515AB88'}:raise ValueError('Unexpected emitter functions')
   entry=entries['func_1515AB88']
   if (entry['value'],entry['size'])!=(0,1028) or hashlib.sha256(code).hexdigest()!=EMITTER_TEXT_SHA256:
    raise ValueError('Paired emitter code or extent changed')
   if {at:[list(v) for v in rows] for at,rows in sites.items()}!=expected or len(expected)!=24:
    raise ValueError('Paired emitter relocations changed')
 if manifest is None and digest in CONTACT_PROFILES:
  # The 101-word contact callback consumes 12 bytes of final alignment.
  contact=m['raw_owner_functions']['func_1515A78C']
  base=contact['value']
  if (base,contact['size'])!=(9940,392):raise ValueError('Unexpected contact extent')
  contact.update(size=404,sha256=DIRECT_CONTACT_BODY_SHA256)
  for f in m['raw_owner_functions'].values():
   if f['value']>=base+392:f['value']+=12
  moved=dict(zip((32,88,96,148,180,252,260,264,300,308,312,360),
                 (32,96,100,156,188,260,268,272,308,320,324,372)))
  def adjust(offset):
   if offset<base:return offset
   if offset>=base+392:return offset+12
   return base+moved[offset-base]
  for table in ('raw_text_relocations','raw_literal_relocations'):
   m[table]={str(adjust(int(k))):v for k,v in m[table].items()}
 if manifest is None and digest in (MOTION_TEXT_SHA256,*DIRECT_MOTION_PROFILES):
  # The direct XYZ schedule loads inverse time one word earlier than the manifest.
  motion=m['raw_owner_functions']['func_15158684']
  if (motion['value'],motion['size'])!=(1492,668):raise ValueError('Unexpected motion extent')
  direct=digest in DIRECT_MOTION_PROFILES
  motion['sha256']=DIRECT_MOTION_BODY_SHA256 if direct else MOTION_BODY_SHA256
  sites=m['raw_text_relocations']
  before,after=str(motion['value']+424),str(motion['value']+(420 if direct else 428))
  if after in sites or before not in sites:raise ValueError('Unexpected motion relocation layout')
  sites[after]=sites.pop(before)
 if set(functions)!=set(m['raw_owner_functions']):raise ValueError('Owner function set changed')
 if digest!=m['raw_text_sha256']:raise ValueError('Complete owner text changed')
 for name,want in m['raw_owner_functions'].items():
  f=functions[name];start,size=f['value'],f['size']
  if(start,size)!=(want['value'],want['size'])or hashlib.sha256(text[start:start+size]).hexdigest()!=want['sha256']:raise ValueError('Owner extent or body changed: '+name)
 actual={str(at):[list(v)for v in rows]for at,rows in refs.items()}
 if actual!=m['raw_text_relocations']:raise ValueError('Owner relocations or addends changed')
 pool_refs={str(at):[list(v)for v in rows]for at,rows in refs.items()if any(n=='.rodata'for _,n in rows)}
 if pool_refs!=m['raw_literal_relocations']or len(pool_refs)!=(16 if split else 22):raise ValueError('Literal reference ownership changed')
 result=dict(function=NAME,verified=True,complete_owner_functions=len(functions),body_words=177,literal_bytes=44,discarded_alignment_bytes=4,literal_relocation_sites=22,retail_symbols=['D_800A63C4','D_800A63C8','D_800A63CC','D_800A63D0','D_800A63D4','D_800A63D8','D_800A63DC','D_800A63E0','D_800A6414','D_800A6418','D_800A641C'])
 if split:
  result.update(split_emitter=True,emitter_verified=emitter is not None)
  if emitter is None:
   result.update(literal_bytes=32,discarded_alignment_bytes=0,literal_relocation_sites=16)
   result['retail_symbols']=result['retail_symbols'][:8]
  else:result['complete_owner_functions']+=1
 return result
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('object',type=Path);p.add_argument('--manifest',type=Path);p.add_argument('--literal-object');a=p.parse_args()
 try:
  emitter=None
  if a.literal_object is not None:
   base,sep,path=a.literal_object.partition('=')
   if base!='D_800A6414' or not sep or not path:raise ValueError('Wrong paired emitter literal base')
   emitter=Path(path)
  q=verify(a.object,a.manifest,emitter=emitter)
  if q.get('split_emitter') and not q['emitter_verified']:raise ValueError('Missing paired emitter object')
 except(ValueError,OSError)as e:p.exit(1,'Record renderer literal gate rejected: '+str(e)+'\n')
 print(json.dumps(q));return q
if __name__=='__main__':main()
