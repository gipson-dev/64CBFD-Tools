"""Exact root C, typed bounded services and SDK32 objects in separate units."""
from tools.tests.game_actor_orientation_phase_15036ce8_match_guest import *
from tools.experiments.game_remaining_donor_candidates import body
from tools.tests.test_game_projected_packet_draw import native_command

HEADER = '''#include <ultra64.h>
extern u8 D_800CC2D0[], D_800C3E78, D_800C3FFA, D_800C35EA;
extern u8 *D_800D154C;
extern f32 D_800C3FE8[], D_80098354, D_80098358, D_8009835C;
typedef s32 (*OrientationPhaseQuery15036CE8)(f32 *, s32, s32, s32, f32, s32, s32);
typedef s32 (*OrientationPhaseApply15036CE8)(s32, s32, f32 *, s32, s32, s32,
                                           s32, s32, s32, s32, s32, s32, s32);
s32 func_150379DC(f32 *, s32, s32, s32, f32, s32, s32);
s32 func_15038620(s32, s32, f32 *, s32, s32, s32, s32, s32, s32, s32, s32, s32, s32);
void func_15036CE8(void);
'''


def native_cases():
    for c in cases():
        if c.index < 4:
            yield c


def prepare():
    root = HEADER + '\n' + body((O / 'candidate-v3.c').read_text(), FN) + '\n'
    service_source = HEADER + r'''
s32 native_query(f32*,s32,s32,s32,f32,s32,s32);
s32 native_apply(s32,s32,f32*,s32,s32,s32,s32,s32,s32,s32,s32,s32,s32);
__attribute__((noinline,noclone))
s32 func_150379DC(f32*out,s32 kind,s32 a2,s32 index,f32 limit,s32 a5,s32 a6){
 return native_query(out,kind,a2,index,limit,a5,a6);}
__attribute__((noinline,noclone))
s32 func_15038620(s32 kind,s32 a1,f32*out,s32 index,s32 first,s32 a5,s32 stage,
 s32 a7,s32 a8,s32 a9,s32 a10,s32 following,s32 a12){
 return native_apply(kind,a1,out,index,first,a5,stage,a7,a8,a9,a10,following,a12);}
'''
    rows = []
    for c in native_cases():
        initial = fixture(c)
        wanted, calls = reference(initial, c)
        fields = (c.identity, c.stage, c.present, c.gate, c.flags, c.first, c.k0, c.k1, c.k2,
                  c.index, c.mutation, c.after_stage, c.seed,
                  read(initial, STATE + 0x3a, 2), read(initial, STATE + 0x40, 2),
                  wanted[PHASE], wanted[INDEX], read(wanted, STATE + 0x3a, 2),
                  read(wanted, STATE + 0x40, 2), read(wanted, FLAG_OBJECT + 0x2f8, 2),
                  read(wanted, K0), read(wanted, K1), read(wanted, K2),
                  *(read(wanted, OUTPUT + 4 * i) for i in range(3)), len(calls))
        arguments = [list(args) + [0] * (13 - len(args)) for target, args in calls]
        arguments += [[0] * 13 for i in range(2 - len(arguments))]
        rows.append('{%s,{{%s},{%s}}}' % (','.join('0x%Xu' % value for value in fields),
                                         ','.join('0x%Xu' % value for value in arguments[0]),
                                         ','.join('0x%Xu' % value for value in arguments[1])))
    harness = HEADER + r'''
typedef struct{u8 retained00[4];u8 identity;u8 retained05[0x31F];u8*state;u8 retained328[4];}NativeActor;
typedef struct{f32 field00;u8 retained04[0x36];s16 field3A;u8 retained3C[4];s16 field40;u8 retained42[6];}NativeState;
typedef struct{u8 retained00[0x2F8];u16 flags;u8 retained2FA[6];}NativeFlags;
typedef char actor_size[sizeof(NativeActor)==0x32C?1:-1];
typedef char actor_home[__builtin_offsetof(NativeActor,state)==0x324?1:-1];
typedef char state_size[sizeof(NativeState)==72?1:-1];
typedef char state_homeA[__builtin_offsetof(NativeState,field3A)==0x3A?1:-1];
typedef char state_homeB[__builtin_offsetof(NativeState,field40)==0x40?1:-1];
typedef char flags_home[__builtin_offsetof(NativeFlags,flags)==0x2F8?1:-1];
struct Case{u32 identity,stage,present,gate,flags,first,k0,k1,k2,index,mutation,afterStage,seed,
 initialA,initialB,wantStage,wantIndex,wantA,wantB,wantFlags,wantK0,wantK1,wantK2,
 wantOut0,wantOut1,wantOut2,callCount;u32 args[2][13];};
static const struct Case cases[]={ROWS};static const struct Case*c;
NativeActor nativeActorSlots[4];static NativeState state;static NativeFlags flags;
u8 D_800C3E78,D_800C3FFA,D_800C35EA;u8*D_800D154C;
f32 D_800C3FE8[3],D_80098354,D_80098358,D_8009835C;
static u32 observed,error;
static f32 real(u32 word){union{u32 word;f32 value;}v;v.word=word;return v.value;}
static u32 word(f32 value){union{u32 word;f32 value;}v;v.value=value;return v.word;}
static void fill(void*ptr,u32 bytes,u32 seed){u8*p=ptr;u32 i;for(i=0;i<bytes;i++)p[i]=(u8)(i*29+seed*13+90);}
static void observe(const u32*a,u32 size){u32 i;
 if(observed>=c->callCount){error=1;observed++;return;}
 for(i=0;i<size;i++)if(a[i]!=c->args[observed][i])error=2;
 observed++;}
s32 native_query(f32*out,s32 kind,s32 a2,s32 index,f32 limit,s32 a5,s32 a6){
 u32 a[7]={0x800C3FE8u,(u32)kind,(u32)a2,(u32)index,word(limit),(u32)a5,(u32)a6};
 if(out!=D_800C3FE8)error=3;observe(a,7);
 D_800C3FE8[0]=real(0x3F000000u+(u32)kind*0x1000u+(u32)index);
 D_800C3FE8[1]=real(0x40000000u+(u32)index*0x100u+(u32)kind);
 D_800C3FE8[2]=real(0xBF000000u+(u32)kind*0x10u+(u32)index);
 if(c->mutation&1){D_800C3E78=(u8)((c->index+1)%4);D_800C3FFA=(u8)c->afterStage;
  flags.flags=(u16)(c->flags^0x100u);D_80098354=real(c->k0^0x80000000u);
  D_80098358=real(c->k1^0x80000000u);D_8009835C=real(c->k2^0x80000000u);}
 return (s32)0xA5000002u;}
s32 native_apply(s32 kind,s32 a1,f32*out,s32 index,s32 first,s32 a5,s32 stage,
 s32 a7,s32 a8,s32 a9,s32 a10,s32 following,s32 a12){
 u32 a[13]={(u32)kind,(u32)a1,0x800C3FE8u,(u32)index,(u32)first,(u32)a5,(u32)stage,
  (u32)a7,(u32)a8,(u32)a9,(u32)a10,(u32)following,(u32)a12};
 if(out!=D_800C3FE8)error=4;observe(a,13);
 if(c->mutation&2){D_800C3FFA=(u8)c->afterStage;D_800C3FE8[1]=real(0x40800000u+c->seed);}
 return (s32)0x89ABCDEFu;}
static u32 initial_output(u32 axis){u32 i,result=0;for(i=0;i<4;i++)result=(result<<8)|(u8)((axis*4+i)*29+c->seed*13+90);return result;}
static u32 run(void){u32 i,j,k;
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  c=&cases[i];observed=error=0;
  for(j=0;j<4;j++){fill(&nativeActorSlots[j],sizeof(NativeActor),c->seed);nativeActorSlots[j].state=NULL;}
  fill(&state,sizeof(state),c->seed);state.field00=real(c->first);state.field3A=(s16)c->initialA;state.field40=(s16)c->initialB;
  fill(&flags,sizeof(flags),c->seed);flags.flags=(u16)c->flags;
  nativeActorSlots[c->index].identity=(u8)c->identity;
  nativeActorSlots[c->index].state=c->present?(u8*)&state:NULL;
  D_800C3E78=(u8)c->index;D_800C3FFA=(u8)c->stage;D_800C35EA=(u8)c->gate;D_800D154C=(u8*)&flags;
  D_80098354=real(c->k0);D_80098358=real(c->k1);D_8009835C=real(c->k2);
  for(j=0;j<3;j++)D_800C3FE8[j]=real(initial_output(j));
  func_15036CE8();
  if(error)return 10+error;
  if(observed!=c->callCount)return 15;
  if(D_800C3FFA!=c->wantStage||D_800C3E78!=c->wantIndex||D_800C35EA!=c->gate||D_800D154C!=(u8*)&flags)return 16;
  if((u16)state.field3A!=c->wantA||(u16)state.field40!=c->wantB||word(state.field00)!=c->first||flags.flags!=c->wantFlags)return 17;
  if(word(D_80098354)!=c->wantK0||word(D_80098358)!=c->wantK1||word(D_8009835C)!=c->wantK2)return 18;
  if(word(D_800C3FE8[0])!=c->wantOut0||word(D_800C3FE8[1])!=c->wantOut1||word(D_800C3FE8[2])!=c->wantOut2)return 19;
  for(j=0;j<sizeof(state);j++)if(j>=4&&!(j>=0x3A&&j<0x3C)&&!(j>=0x40&&j<0x42))
   if(((const u8*)&state)[j]!=(u8)(j*29+c->seed*13+90))return 20;
  for(j=0;j<4;j++)for(k=0;k<sizeof(NativeActor);k++){
   if(k>=0x324&&k<0x328)continue;if(j==c->index&&k==4)continue;
   if(((const u8*)&nativeActorSlots[j])[k]!=(u8)(k*29+c->seed*13+90))return 21;}
 }
 return 0;}
__attribute__((force_align_arg_pointer))void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    harness = harness.replace('ROWS', ',\n'.join(rows))
    return root, service_source, harness, len(rows)


def run_native(root, service_source, harness, label, opt):
    paths = []
    for suffix, source in (('root', root), ('service', service_source), ('harness', harness)):
        path = O / (label + '-' + suffix + '.c')
        assert not path.exists()
        path.write_text(source)
        paths.append(path)
    executable = O / (label + '.bin')
    assert not executable.exists()
    command = native_command(opt) + ['-fstrict-aliasing', '-flto', *(str(path) for path in paths),
                                     '-Wl,--defsym=D_800CC2D0=nativeActorSlots', '-o', str(executable)]
    q = subprocess.run(command, cwd=R, capture_output=True, text=True)
    (O / (label + '-compile.log')).write_text(q.stdout + q.stderr)
    assert q.returncode == 0 and not (q.stdout or q.stderr), q.stdout + q.stderr
    q = subprocess.run([str(executable)], cwd=R, capture_output=True, text=True)
    assert not (q.stdout or q.stderr)
    return dict(profile=opt, exit_code=q.returncode, executable_SHA256=sha(executable),
                source_SHA256=[sha(path) for path in paths])


def main():
    dest = O / 'native-v10.json'
    assert not dest.exists()
    assert json.loads((O / 'guest-v9.json').read_bytes())['passed']
    root, service_source, harness, count = prepare()
    profiles = [run_native(root, service_source, harness, 'native-v10-' + opt[1:], opt) for opt in ('-O0', '-O2', '-O3')]
    assert all(row['exit_code'] == 0 for row in profiles), profiles
    result = dict(passed=True, cases_per_profile=count, executions=count * 3, profiles=profiles,
                  SDK32_separate_units_strict_aliasing_LTO_trap_UBSan=True,
                  exact_root_C_body_with_qualified_typed_external_contracts=True,
                  typed_actual_actor_state_and_flag_objects=True,
                  native_array_address_view_bound_to_actual_typed_slots_by_GNU_linker=True,
                  no_byte_array_pointer_field_fixtures=True, actual_selector_domain='0..3',
                  private_frame_layout_not_a_native_C_contract=True, bounded_unmatched_providers=True,
                  source_installed=False, matching_credit=0)
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
