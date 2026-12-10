"""SDK32 complete constructor and actual C forwarding wrapper, valid C domains."""
from tools.tests.game_pulse_model_constructor_151b5bf0_match_guest import *
from tools.experiments.game_remaining_donor_candidates import body
from tools.tests.test_game_projected_packet_draw import native_command

FIELDS=(*((o,4)for o in range(0,84,4)),(84,2),(86,2),(88,1),(92,4),
        *((o,1)for o in range(96,105)),(106,1),(108,4),(112,1),(114,2),(116,2))

def native_cases():
    for c in cases():
        if c.shift>8 or c.alias>2:continue
        if any(v&0x7f800000==0x7f800000 for v in(c.scale,c.field04,c.field4C)):continue
        yield c

def prepare():
    selected=(O/'candidate-v17.c').read_text()
    declarations=selected[selected.index('extern f32 D_800AA430;'):selected.index('/* Create the pulsing model')]
    header='#include <ultra64.h>\n#include <string.h>\n'+declarations
    root=header+'\n'+body(selected,FN)+'\n'
    wrap=body((B/'conker/src/game/generated_15F680.c').read_text(),'func_15132A4C').replace('func_15132A4C(', 'actual_wrapper(',1)
    service=header+'\ntypedef struct ExtendedState15F680 ExtendedState15F680;\nvoid *func_1513264C(u8*,s32,s32,ExtendedState15F680*,s32,u8,s32);\n'+wrap+'\n'
    rows=[]
    for c in native_cases():
        v=reference(fixture(c),c);d=v['descriptor']
        fields=(U(c.duration),c.shift,c.velocity,c.angular,c.flag,c.outcome,c.scale,c.field04,c.field4C,c.field60,c.slot,U(c.context),U(c.reserved),c.alias,c.pattern,c.mutation,c.checksum)
        values=[read(d,off,n)for off,n in FIELDS]
        rows.append('{%s,{%s}}'%(','.join('0x%Xu'%x for x in fields),','.join('0x%Xu'%x for x in values)))
    harness=header+r'''
typedef char vector_size[sizeof(PulseModelVector3)==12?1:-1];
typedef char descriptor_size[sizeof(PulseModelDescriptor124)==124?1:-1];
typedef char payload_size[sizeof(PulseModelPayload8)==8?1:-1];
typedef char duration_offset[__builtin_offsetof(PulseModelDescriptor124,duration)==84?1:-1];
typedef char ratio_offset[__builtin_offsetof(PulseModelDescriptor124,field74)==116?1:-1];
struct Case{u32 duration,shift,velocity,angular,flag,outcome,scale,field04,field4C,field60,slot,context,reserved,alias,pattern,mutation,checksum;u32 wanted[39];};
static const struct Case cases[]={ROWS};
static PulseModelVector3 vectors[4];static u8 child[512];static const struct Case*c;
static u32 callCount,error;f32 D_800AA430;
s8 D_8008FDA8;u32 checksumWords[86];
static const u32 checksumRetail[86]={CHECKSUM_WORDS};
void *func_151B5BF0(const PulseModelVector3*,const PulseModelVector3*,f32,const PulseModelVector3*,const PulseModelVector3*,f32,s16,u8,u32,f32,u8,u8,u8,s32);
void *actual_wrapper(void*,s32,s32,s32,u8,s32);
typedef struct ExtendedState15F680 ExtendedState15F680;
static f32 real(u32 u){union{u32 u;f32 f;}v;v.u=u;return v.f;}
static u32 load(const u8*p,u32 n){u32 i,v=0;for(i=0;i<n;i++)v|=(u32)p[i]<<(8*i);return v;}
static void write(u8*p,u32 v){u32 i;for(i=0;i<4;i++)p[i]=(u8)(v>>(8*i));}
static void observe(u32 t,u32 stage){if(callCount++!=stage)error=1;if(t==0)error=2;}
void *func_15132A4C(void*d,s32 resource,s32 value,s32 bytes,u8 slot,s32 context){
 observe(0x15132A4C,0);if(resource!=3||value!=255||bytes!=8||slot!=c->slot||(u32)context!=c->context)error=3;
 return actual_wrapper(d,resource,value,bytes,slot,context);}
void *func_1513264C(u8*d,s32 resource,s32 value,ExtendedState15F680*state,s32 bytes,u8 slot,s32 context){u32 i;
 static const u8 offsets[]={OFFSETS},widths[]={WIDTHS};
 observe(0x1513264C,1);if(resource!=3||value!=255||state!=NULL||bytes!=8||slot!=c->slot||(u32)context!=c->context)error=4;
 for(i=0;i<39;i++)if(load(d+offsets[i],widths[i])!=c->wanted[i])error=5;
 if(c->outcome)for(i=0;i<124;i++)child[16+i]=d[i];
 if(c->mutation)for(i=0;i<4;i++){u8*p=(u8*)&vectors[i];write(p,load(p,4)^0x80000000u);}
 return c->outcome?child:NULL;}
void *memcpy(void*dst,const void*src,size_t n){u32 i;observe(0x10022EC0,2);
 if(dst!=child+0x170||n!=8||load(src,4)!=0||load((const u8*)src+4,4)!=c->scale)error=6;
 for(i=0;i<n;i++)((u8*)dst)[i]=((const u8*)src)[i];return dst;}
static u32 run(void){u32 i,j,k;void*result;
 static const u32 patterns[4][3]={{0x3F800000,0xC0200000,0x40500000},{0x80000000,1,0x7F800000},
 {0x7FC12345,0xFF800000,0x7F7FFFFF},{0x12345678,0x87654321,0x00100000}};
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){
  const PulseModelVector3 *pos,*rot,*vel,*ang;c=&cases[i];callCount=error=0;D_800AA430=real(0x41C5999A);
  D_8008FDA8=0x5a;
  for(j=0;j<86;j++)checksumWords[j]=checksumRetail[j];
  if(c->checksum==1)checksumWords[85]^=1;
  if(c->checksum==2)for(j=0;j<86;j++){
   checksumWords[j]=0;for(k=0;k<4;k++)checksumWords[j]=(checksumWords[j]<<8)|(((4*j+k)*29+71)&255u);
  }
  for(j=0;j<4;j++)for(k=0;k<3;k++)write((u8*)&vectors[j]+4*k,patterns[(c->pattern+j)%4][k]);
  for(j=0;j<sizeof(child);j++)child[j]=(u8)(j*29+c->pattern*13+90);
  pos=&vectors[c->alias==1?1:0];rot=&vectors[c->alias==2?0:1];
  vel=c->velocity?&vectors[c->alias==2?0:2]:NULL;ang=c->angular?&vectors[c->alias==2?0:3]:NULL;
  result=func_151B5BF0(pos,vel,real(c->scale),rot,ang,real(c->field4C),(s16)c->duration,(u8)c->field60,c->reserved,
    real(c->field04),(u8)c->shift,(u8)c->flag,(u8)c->slot,(s32)c->context);
  if((u8)D_8008FDA8!=(c->checksum?255:0x5a))return 23;
  if(error||callCount!=(c->outcome?3u:2u))return 10+error;
  if(result!=(c->outcome?child:NULL))return 20;
  if(c->outcome&&(load(child+0x170,4)!=0||load(child+0x174,4)!=c->scale))return 21;
  for(j=0;j<4;j++)for(k=0;k<3;k++){
   u32 expected=patterns[(c->pattern+j)%4][k];if(c->mutation&&k==0)expected^=0x80000000u;
   if(load((const u8*)&vectors[j]+4*k,4)!=expected)return 22;
  }
 }
 return 0;}
__attribute__((force_align_arg_pointer)) void _start(void){u32 status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
'''
    assert len(FIELDS)==39
    harness=harness.replace('ROWS',',\n'.join(rows)).replace('OFFSETS',','.join(str(o)for o,n in FIELDS)).replace('WIDTHS',','.join(str(n)for o,n in FIELDS))
    harness=harness.replace('CHECKSUM_WORDS',','.join('0x%Xu'%v for v in struct.unpack('>86I',checksum_bytes())))
    return root,service,harness,len(rows)

def run_native(root,service,harness,label,opt):
    paths=[]
    for suffix,text in(('root',root),('service',service),('harness',harness)):
        p=O/(label+'-'+suffix+'.c');assert not p.exists();p.write_text(text);paths.append(p)
    exe=O/(label+'.bin');assert not exe.exists()
    command=native_command(opt)+['-fstrict-aliasing','-flto','-Wl,--defsym,func_15002FB4=checksumWords','-Wl,--defsym,D_1500310C=checksumWords+344',*(str(p)for p in paths),'-o',str(exe)]
    q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr
    q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);assert not(q.stdout or q.stderr)
    return dict(profile=opt,exit_code=q.returncode,executable_SHA256=sha(exe),source_SHA256=[sha(p)for p in paths])

def main():
    dest=O/'native-v10.json';assert not dest.exists();assert json.loads((O/'guest-v9.json').read_bytes())['passed']
    root,service,harness,count=prepare();rows=[run_native(root,service,harness,'native-v10-'+opt[1:],opt)for opt in('-O0','-O2','-O3')]
    assert all(r['exit_code']==0 for r in rows),rows
    result=dict(passed=True,cases_per_profile=count,executions=count*3,profiles=rows,SDK32_separate_units_strict_aliasing_LTO_trap_UBSan=True,
        complete_root_and_actual_forwarding_wrapper_C=True,
        actual_checksum_u32_array_and_one_past_endpoint_linked=True,checksum_pass_and_two_fail_fixtures=True,CORE_resource_factory_bounded=True,
        all14_argument_lanes_and_created_pointer_return=True,descriptor112_assigned_bytes_and_payload8_observed=True,
        descriptor12_retained_bytes_not_portable_values=True,native_shift0_through8_and_finite_scalar_float_arguments=True,
        vector_object_representation_bits_copied_without_arithmetic=True,no_nonportable_stack_or_interior_vector_aliases_native=True,
        original_direct_callers_and_pointer_literals_absent_but_computed_callers_not_excluded=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
