"""Actual SDK32 constructor/callback/transform/factory/list C, with typed observers."""
from tools.tests.game_owner_attachment_effect_1519d030_match_guest import *
import tools.tests.game_owner_attachment_effect_1519d030_match_inventory as inventory
inventory.SELECTED = O / 'candidate-v44.c'
SELECTED = inventory.SELECTED
from tools.tests.test_game_projected_packet_draw import native_command

def shared_header():
    owner=(B/'conker/src/game/generated_174BF0.c').read_text();a=owner.index('typedef struct { s32 words[9]; } EffectOptional15147A80;');b=owner.index('void *func_15167A68(',a)
    node=(B/'conker/src/game/generated_179F30.c').read_text();a2=node.index('typedef struct GameListNode {');b2=node.index('} GameListNode;',a2)+len('} GameListNode;')
    source=SELECTED.read_text();signatures=[definition(source,n).split('{',1)[0]+';'for n in(FN,CB,'func_1519E304')]
    return prefix()+'\n'+owner[a:b]+'\n'+node[a2:b2]+'\n'+'\n'.join(signatures)+'\nvoid func_15143134(f32*,f32*,u8*);\nvoid *func_15167A68(s32,s32,s32,s32,u8,u8);void bzero(void*,int);u8*func_1515D480(s32);u8*func_1515D440(void);extern s32 D_80082FA0;\nu8*provider_body_15147A80(void*,s32,s32,s32,s32,s32,s32,s32,void*,u8,s32);\n'
def cases_native():
    out=[];seen=set()
    for c in corpus():
        if c.mutation&2:continue
        c=replace(c,phase=0)
        if c not in seen:out.append(c);seen.add(c)
    for byte in range(256):out.append(Case(index=byte&7,channel=byte,persistent=byte,seed=byte,count=byte))
    return out
def prepare():
    header=shared_header();text=SELECTED.read_text();root=definition(text,FN);helper=definition(text,'func_1519E304');callback=definition(text,CB)
    factory=definition((B/'conker/src/game/generated_174BF0.c').read_text(),'func_15147A80').replace('func_15147A80','provider_body_15147A80',1)
    member=definition((B/'conker/src/game/generated_179F30.c').read_text(),'func_1514ED3C')
    rows=[]
    for c in cases_native():rows.append('{'+','.join('0x%Xu'%U(v)for v in(bool(c.owner),c.index,c.duration,c.persistent,c.channel,c.context,c.present,c.allocated,c.mutation,c.seed,c.count))+'}')
    golden='struct Case{u32 ownerPresent,index,duration,persistent,channel,context,present,allocated,mutation,seed,count;};\nstatic const struct Case cases[]={\n'+',\n'.join(rows)+'\n};\n'
    observers=r'''
GOLDEN
OwnerEffectPreset1519D030 D_800A8B80[8];s32 D_80082FA0;
static const struct Case*c;static u8*ownerBytes,*effectBytes;static OwnerEffectRecord1519E464*record;
static GameListNode*listNode;static u8*matrixBytes;static u32 error,builds,allocations,transforms,links,fromCallback;
static u8 seenChannels[256],seenCounts[256];
static u32 word(f32 f){union{u32 i;f32 f;}v;v.f=f;return v.i;}
static void bytes(void*p,u32 n,u32 seed){u32 i;for(i=0;i<n;i++)((u8*)p)[i]=(u8)(i*13+seed*19+90);}
static void*allocate(u32 n){u32 args[6]={0,n,3,0x22,0xffffffffu,0},answer;__asm__ volatile("int $0x80":"=a"(answer):"0"(90),"b"(args):"memory");return(void*)answer;}
''' + definition((B/'conker/src/libultra/libc/string.c').read_text(), 'memcpy') + r'''
void bzero(void*d,int n){int i;for(i=0;i<n;i++)((u8*)d)[i]=0;}
u8*func_1515D480(s32 n){(void)n;error=1;return NULL;}
u8*func_1515D440(void){error=1;return NULL;}
static u32 expectedContext(void){return fromCallback?c->context&255:c->context;}
static u32 expectedPersistent(void){return fromCallback?c->persistent&1:((c->persistent&255)!=0);}
static u32 expectedFlags(void){return 2+expectedPersistent()+(c->present?4:0);}
static void verifyRequest(const OwnerEffectRequest1519D030*q){u32 j;
 if((u16)q->duration!=(c->duration&65535)||q->flags!=expectedFlags()||q->kind!=4||q->count!=(u8)c->count)error=2;
 if(c->present)for(j=0;j<3;j++)if(word(q->point.v[j])!=word((const f32[]){11,-12,13}[j]+(f32)(c->seed%4)))error=2;
}
__attribute__((noinline,noclone))u8*func_15147A80(void*request,s32 payloadBytes,s32 entryBytes,s32 active,s32 first,s32 second,s32 resourceBytes,s32 value,void*optional,u8 channel,s32 context){
 builds++;if(payloadBytes!=96||entryBytes!=36||active!=3||first!=3||second!=3||resourceBytes||value||optional||channel!=(u8)c->channel||(u32)context!=expectedContext())error=3;
 verifyRequest((OwnerEffectRequest1519D030*)request);seenCounts[((OwnerEffectRequest1519D030*)request)->count]=1;
 return provider_body_15147A80(request,payloadBytes,entryBytes,active,first,second,resourceBytes,value,optional,channel,context);
}
__attribute__((noinline,noclone))void*func_15167A68(s32 kind,s32 context,s32 size,s32 one,u8 channel,u8 another){
 allocations++;if(kind!=34||(u32)context!=expectedContext()||size!=256+(u8)c->count*36||one!=1||channel!=(u8)c->channel||another!=1)error=4;seenChannels[channel]=1;
 if(c->mutation&4){((struct127*)ownerBytes)->y_position=555;D_800A8B80[c->index].secondScale=888;}
 return c->allocated?effectBytes:NULL;
}
__attribute__((noinline,noclone))void func_15143134(f32*point,f32*output,u8*matrix){u32 j;transforms++;
 if(matrix!=matrixBytes+((c->seed*7)&7)*64)error=5;
 if(word(point[0])!=word(.25f)||word(point[1])!=word(-.5f)||word(point[2])!=word(1.0f))error=5;
 for(j=0;j<3;j++)output[j]=(const f32[]){11,-12,13}[j]+(f32)(c->seed%4);
 if(c->mutation&1){point[0]=99;((struct127*)ownerBytes)->x_position=777;((struct127*)ownerBytes)->unique_id^=0x80;D_800A8B80[c->index].firstScale=999;}
}
__attribute__((noinline,noclone))s32 func_1514EC1C(s32 object,s32 ownerAddress,s16 key){links++;
 if((u32)object!=(u32)effectBytes||(u32)ownerAddress!=(u32)ownerBytes||key!=16)error=6;return 0;
}
static void init(void){u32 i,j;struct127*actor=(struct127*)ownerBytes;
 error=builds=allocations=transforms=links=0;bytes(ownerBytes,4096,c->seed);bytes(effectBytes,16384,c->seed);bytes(record,sizeof(*record),c->seed);bytes(listNode,sizeof(*listNode),c->seed);
 actor->interaction_state=1;actor->unique_id=(u8)(c->seed*29+107);actor->x_position=1.25f+(f32)(c->seed%4);actor->y_position=-2.5f+(f32)(c->seed%4);actor->z_position=3.75f+(f32)(c->seed%4);
 actor->unk1D4=c->present?(struct255*)matrixBytes:NULL;*(GameListNode**)(ownerBytes+0x2f4)=listNode;
 listNode->next=NULL;listNode->prev=NULL;listNode->unk10=(s32)record;listNode->unk1C=16;
 for(i=0;i<8;i++){OwnerEffectPreset1519D030*p=&D_800A8B80[i];bytes(p,sizeof(*p),c->seed);p->firstScale=1.5f;p->secondScale=-2.25f;p->field08=(u8)(c->seed+55);p->count=(s32)c->count;p->matrixIndex=(u8)((c->seed*7)&7);p->point.v[0]=.25f;p->point.v[1]=-.5f;p->point.v[2]=1;
  p->field20=-32768;p->field22=32767;p->field24=-1;p->field28=2.5f;p->field2C=-3.5f;p->field30=4.5f;p->field34=-5.5f;p->field38=0x1234;p->field3A=(s16)0x8001;
  for(j=0;j<4;j++)p->color[j]=(u8)(c->seed*13+j*31);
 }
 record->context=(u8)c->context;record->slot=(u8)c->channel;record->flags=(u8)c->persistent;record->duration=(s16)c->duration;record->payload.owner=ownerBytes;record->payload.identity=actor->unique_id;record->payload.preset=(s32)c->index;
}
static s32 verifyCreated(void){u32 i;OwnerEffectPayload1519D030*p=(OwnerEffectPayload1519D030*)(effectBytes+160);EffectCore15147A80*h=(EffectCore15147A80*)effectBytes;OwnerEffectRequest1519D030 request;
 if(h->payload!=effectBytes+160||h->end!=effectBytes+256||h->resourceBytes||h->value||h->state||h->trailing)return 11;
 for(i=0;i<4;i++)if(h->entries[i])return 11;
 for(i=0;i<6;i++)if(h->flags[i]!=(i<3?0:3))return 11;
 for(i=0;i<16;i++)if(h->cleared[i])return 11;
 for(i=0;i<3;i++)if(word(h->position[i])!=0)return 11;
 if(((u8*)&h->optional)[28]!=0)return 11;
 memcpy(&request,h->request,sizeof(request));verifyRequest(&request);if(error)return 10+error;
 if(p->binding.owner!=(struct127*)ownerBytes||p->binding.ownerIdentity!=(u8)(c->seed*29+107)||p->binding.matrixIndex!=((c->seed*7)&7)||p->binding.flags!=2||p->binding.reserved7)return 12;
 for(i=0;i<3;i++){
  u32 point=word((const f32[]){.25f,-.5f,1}[i]);if(i==0&&c->present&&(c->mutation&1))point=word(99);
  if(word(p->binding.point.v[i])!=point)return 13;
  if(c->present&&word(p->position.v[i])!=word((const f32[]){11,-12,13}[i]+(f32)(c->seed%4)))return 13;
  if(word(p->ownerPosition.v[i])!=word((const f32[]){1.25f,-2.5f,3.75f}[i]+(f32)(c->seed%4)))return 14;
 }
 if(word(p->field20)||word(p->field2C)||word(p->firstScale)!=word(1.5f)||word(p->secondScale)!=word(-2.25f)||word(p->field30)!=word(4.5f)||word(p->field34)!=word(-3.5f)||word(p->field38)!=word(2.5f)||word(p->field3C)!=word(-5.5f))return 15;
 if(p->field40!=(u8)(c->seed+55)||(u16)p->field42!=0x8000||(u16)p->field44!=0x7fff||(u16)p->field46!=0xffff||(u16)p->field48!=0x1234||(u16)p->field4A!=0x8001||p->presetIndex!=(u8)c->index)return 16;
 for(i=0;i<4;i++)if(p->color[i]!=(u8)(c->seed*13+i*31))return 17;
 for(i=256;i<256u+(u32)(u8)c->count*36u+32u;i++)if(effectBytes[i]!=(u8)(i*13+c->seed*19+90))return 18;
 return 0;
}
static s32 run(void){u32 i,live,same,member;u8*result;int status;
 ownerBytes=allocate(4096);effectBytes=allocate(16384);record=allocate(4096);listNode=allocate(4096);matrixBytes=allocate(4096);
 if((u32)ownerBytes>=0xfffff000u||(u32)effectBytes>=0xfffff000u||(u32)record>=0xfffff000u||(u32)listNode>=0xfffff000u||(u32)matrixBytes>=0xfffff000u)return 99;
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  c=&cases[i];fromCallback=0;init();result=func_1519D030(c->ownerPresent?ownerBytes:NULL,(s32)c->index,(s16)c->duration,(u8)c->persistent,(u8)c->channel,(s32)c->context);
  if(error)return 10+error;if(builds!=c->ownerPresent||allocations!=c->ownerPresent||transforms!=(c->ownerPresent&&c->present))return 18;
  if(result!=(c->ownerPresent&&c->allocated?effectBytes:NULL))return 19;if(result){status=verifyCreated();if(status)return status;}
  if(!c->ownerPresent)continue; /* Callback contract requires a valid owner. */
  for(live=0;live<2;live++)for(same=0;same<2;same++)for(member=0;member<2;member++){
   fromCallback=1;init();((struct127*)ownerBytes)->interaction_state=live?1:0;if(!same)record->payload.identity^=128;if(!member)listNode->unk10^=1;
   func_1519E464(record);if(error)return 10+error;
   if(builds!=(live&&same&&c->present)||allocations!=builds||transforms!=builds||links!=(builds&&c->allocated&&member))return 18;
   if(live&&same&&!c->present){if(record->duration!=(s16)c->duration||record->flags!=(u8)c->persistent)return 19;}
   else if(record->duration!=-1||record->flags!=(u8)(c->persistent|1))return 19;
   if(builds&&c->allocated){status=verifyCreated();if(status)return status;}
  }
 }
 for(i=0;i<256;i++)if(!seenChannels[i]||!seenCounts[i])return 19;return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=(u32)run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    return header,root,helper,callback,factory,member,observers,golden,len(rows)
def compile_run(parts,label,opt):
    header,root,helper,callback,factory,member,observers,golden,count=parts;gp=O/'native-contract-v45.h'
    if gp.exists():assert gp.read_text()==header
    else:gp.write_text(header)
    paths=[]
    for role,text in(('root',root),('helper',helper),('callback',callback),('factory',factory),('membership',member),('observers',observers.replace('GOLDEN',golden))):
        p=O/(label+'-'+role+'.c');assert not p.exists();p.write_text('#include "'+gp.name+'"\n'+text+'\n');paths.append(p)
    exe=O/(label+'.bin');assert not exe.exists();cmd=native_command(opt)+['-fno-builtin','-fstrict-aliasing','-flto','-Wlto-type-mismatch','-fmax-errors=3','-fno-diagnostics-show-caret',*(str(p)for p in paths),'-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],capture_output=True,text=True,timeout=45);assert not(q.stdout or q.stderr);return dict(profile=opt,exit=q.returncode,cases=count,executable_SHA256=sha(exe),golden_SHA256=hashlib.sha256(golden.encode()).hexdigest())
def main():
    dest=O/'native-v45.json';assert not dest.exists()and json.loads((O/'guest-v38.json').read_bytes())['passed'];parts=prepare();results=[compile_run(parts,'native-v45-'+opt[1:],opt)for opt in('-O0','-O2','-O3')];assert all(r['exit']==0 for r in results),results
    changes={
      'owner_identity':(1,'actor->unique_id;','actor->unique_id ^ 1;'),
      'drop_initial_flags':(1,'request.flags = flags | 2;','request.flags = flags;'),
      'preset_scale':(1,'payload.firstScale = preset->firstScale;','payload.firstScale = preset->secondScale;'),
      'point_copy':(1,'payload.binding.point = preset->point;','payload.binding.point.v[0] = 0; payload.binding.point.v[1] = preset->point.v[1]; payload.binding.point.v[2] = preset->point.v[2];'),
      'drop_transformed_flag':(1,'request.flags |= 4;','request.flags |= 8;'),
      'factory_entry_width':(1,'&request, 0x60, 0x24,','&request, 0x60, 0x20,'),
      'factory_selector':(1,'0x24, 3, 3, 3,','0x24, 2, 3, 3,'),
      'factory_payload_short':(1,'0x60, 0x24,','0x5C, 0x24,'),
      'copy_payload_short':(1,'&payload, sizeof(payload)','&payload, sizeof(payload) - 4'),
      'callback_bad_mask':(3,'maskedFlags = record->flags & 1;','maskedFlags = record->flags & 2;'),
      'callback_bad_member_key':(3,'(s32)record, NULL)','(s32)record + 1, NULL)'),
      'callback_bad_link_key':(3,'(s32)payload->owner, 0x10);','(s32)payload->owner, 0x11);'),
      'callback_bad_retired_flag':(3,'record->flags |= 1;','record->flags |= 2;'),
    }
    controls=[]
    for name,(index,old,new)in changes.items():
        variant=list(parts);assert variant[index].count(old)==1,(name,variant[index].count(old));variant[index]=variant[index].replace(old,new,1);row=compile_run(tuple(variant),'negative-v45-'+name,'-O2');assert 11<=row['exit']<=19,(name,row);controls.append(dict(name=name,**row))
    result=dict(passed=True,cases_per_profile=parts[-1],direct_constructor_runs_per_profile=parts[-1],actual_callback_runs_per_profile=sum(bool(c.owner)for c in cases_native())*8,profiles=results,ordinary_defined_C_controls=len(controls),controls=controls,SDK32_six_actual_translation_units=True,actual_SDK_memcpy_body_and_size_t_executed=True,actual_C_constructor_callback_transform_wrapper_factory_and_membership_bodies=True,deep_transform_and_three_argument_attach_are_typed_observer_boundaries=True,provider_C_body_only_renamed_behind_argument_observer=True,allocated_untagged_owner_record_node_and_effect_storage=True,actual_SDK_owner_scalar_and_matrix_pointer_types=True,all256_actual_allocator_channels_and_factory_counts_asserted=True,strict_aliasing_LTO_and_trap_UBSan=True,no_signal_timeout_or_invalid_access_control_credit=True,indeterminate_reserved_bytes_and_absent_transform_position_not_compared_as_C_values=True,guest_only_incoming_home_mutations_excluded_from_native=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='controls'}),flush=True)
if __name__=='__main__':main()
