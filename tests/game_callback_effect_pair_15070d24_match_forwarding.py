"""SDK-native checks of the two changed matrix/point forwarding windows."""
from tools.tests.game_callback_effect_pair_15070d24_match_native import build_run
from tools.tests.game_callback_effect_pair_15070d24_match_interfaces import *


def prepare():
    source=SELECTED.read_text();one=definition(source,'func_150718E4');two=definition(source,'func_15071A64')
    a=one.index('        func_15143134(');z=one.index('        func_151C329C(',a)
    window1='static void window1(u8 temp_t1){ActorEffectPoint15070D24 sp24;\n'+one[a:z]+' inspect(&sp24.point);}\n'
    a=two.index('            func_15143134(');z=two.index('            func_151DC484(',a)
    window2='static void window2(void){ActorEffectPoint15070D24 sp4C;\n'+two[a:z]+' inspect(&sp4C.point);}\n'
    head=prefix()+'''\nstatic void inspect(struct17*);\n'''
    support=r'''
typedef union{struct255 alignment;u8 bytes[0x440];}MatrixStorage;
typedef struct{u8 prefix[32];struct127 actor;u8 tail[32];}ActorStorage;
static MatrixStorage matrices[2];static ActorStorage instances[2],expected[2];
static volatile u32 addressIndex;static u32 activeWindow,selector,selected,calls,error;static f32*retained;
struct127*D_800D154C;f32 D_800A5480[3],D_80099BBC[3];
static void fill(void*p,u32 n,u32 seed){u32 i;for(i=0;i<n;i++)((u8*)p)[i]=(u8)(i*29+seed*11+90);}
void func_15143134(f32*input,f32*output,u8*matrix){u32 i;
 if(calls++!=0||input!=(activeWindow?D_80099BBC:D_800A5480)||matrix!=matrices[selected].bytes+(activeWindow?0x3c0:selector*64))error=11;
 for(i=0;i<3;i++)if(input[i]!=(activeWindow?(f32)(17+i):(f32)i))error=11;
 retained=output;output[0]=1.25f;output[1]=-2.5f;output[2]=3.75f;
 D_800D154C=&instances[selected^1].actor;D_800D154C->unk180=31.5f;
}
static void inspect(struct17*p){
 if(calls++!=1||(void*)p!=(void*)retained||p->unk0!=1.25f||p->unk4!=(activeWindow?-2.5f:51.5f)||p->unk8!=3.75f)error=11;
}
static s32 run(void){u32 n,i,j;
 for(n=0;n<64;n++){
  activeWindow=n&1;selector=(n>>1)%16;addressIndex=(n>>5)&1;selected=addressIndex;
  for(i=0;i<2;i++){fill(&instances[i],sizeof(instances[i]),n);fill(&matrices[i],sizeof(matrices[i]),n);}
  instances[selected].actor.unk1D4=(struct255*)matrices[selected].bytes;instances[selected^1].actor.unk180=-99.5f;
  expected[0]=instances[0];expected[1]=instances[1];expected[selected^1].actor.unk180=31.5f;
  for(i=0;i<3;i++){D_800A5480[i]=(f32)i;D_80099BBC[i]=(f32)(17+i);}
  D_800D154C=&instances[selected].actor;error=calls=0;retained=0;
  if(activeWindow)window2();else window1((u8)selector);retained=0;
  if(error||calls!=2||D_800D154C!=&instances[selected^1].actor)return 11;
  for(i=0;i<2;i++)for(j=0;j<sizeof(instances[i]);j++)if(((u8*)&instances[i])[j]!=((u8*)&expected[i])[j])return 12;
  for(i=0;i<2;i++)for(j=0;j<sizeof(matrices[i]);j++)if(((u8*)&matrices[i])[j]!=(u8)(j*29+n*11+90))return 13;
 }
 return 0;
}
__attribute__((force_align_arg_pointer))void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
    return head,window1+window2,support


def main():
    dest=O/'forwarding-v26.json';assert not dest.exists()and json.loads((O/'neighbor-v25.json').read_bytes())['passed']
    assert same_functions(BASE,RAW,(FN,))==327 and normalized_pools(BASE)==normalized_pools(RAW)
    head,windows,support=prepare();profiles=[]
    for opt in('-O0','-O2','-O3'):
        row=build_run(head,windows,support,'forwarding-v26-'+opt[1:],opt);assert row['exit']==0,row;profiles.append(row)
    controls={'zero_vector':windows.replace('func_15143134(D_800A5480','func_15143134(D_80099BBC'),'actor_vector':windows.replace('func_15143134(D_80099BBC','func_15143134(D_800A5480'),'matrix_stride':windows.replace('temp_t1 << 6','temp_t1 << 5'),'matrix_offset':windows.replace('+ 0x3C0','+ 0x3BC'),'post_transform_height':windows.replace('+ 20.0f','+ 19.0f')}
    for name,bad in controls.items():
        assert bad!=windows;row=build_run(head,bad,support,'forwarding-v26-bad-'+name,'-O2');assert row['exit']==11,(name,row)
    result=dict(passed=True,actual_changed_transform_forwarding_windows_extracted_from_both_existing_callers=True,native_cases_per_profile=64,profiles=profiles,effective_normal_exit11_controls=list(controls),actual_f32_arrays_struct17_point_views_and_transform_C_signature=True,two_live_actor_addresses_legal_provider_actor_mutation_and_matrix_canaries=True,complete328_owner_raw_words_bindings_pools_fixed_by_interface_edit=True,preexisting_selector_host_endianness_and_surface_payload_API_not_newly_reconstructed=True,whole_old_caller_native_algorithm_parity_not_claimed=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main()
