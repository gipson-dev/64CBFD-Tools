"""Actual SDK32 objects, separate typed caller and complete native public traces."""
from tools.tests.game_companion_presets_151dc6a0_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import resource
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
PUBLIC=132;RECORD=240;RESULT=2300;PADDING=(0x2e,0x2f,0x3a,0x3b,0x41,0x42,0x43)
HARNESS=r'''
#include "native-types-v17.h"
typedef struct {u8 before[16];vertex value;u8 after[52];} NativePoint;
typedef char actual_layouts[sizeof(void*)==4&&sizeof(vertex)==12&&sizeof(NativePoint)==80&&sizeof(CompanionBand151DC6A0)==72&&
 __builtin_offsetof(CompanionBand151DC6A0,position)==8&&__builtin_offsetof(CompanionBand151DC6A0,field14)==0x14&&
 __builtin_offsetof(CompanionBand151DC6A0,field18)==0x18&&__builtin_offsetof(CompanionBand151DC6A0,field2C)==0x2c&&
 __builtin_offsetof(CompanionBand151DC6A0,field3C)==0x3c&&__builtin_offsetof(CompanionBand151DC6A0,field44)==0x44?1:-1];
f32 D_800AB518,D_800AB51C,D_800AB520,D_800AB524;
static NativePoint input;static u32 marks[9],header[10],calls,integerIndex,error;
static u8 records[9][240];
static void copy(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static void zero(void*p,u32 n){u8*a=p;u32 i;for(i=0;i<n;i++)a[i]=0;}
static void read_all(void*ptr,u32 n){u8*p=ptr;s32 k;while(n){__asm__ volatile("int $0x80":"=a"(k):"0"(3),"b"(0),"c"(p),"d"(n):"memory");if(k<=0||(u32)k>n)__builtin_trap();p+=k;n-=k;}}
static void write_all(const void*ptr,u32 n){const u8*p=ptr;s32 k;while(n){__asm__ volatile("int $0x80":"=a"(k):"0"(4),"b"(1),"c"(p),"d"(n):"memory");if(k<=0||(u32)k>n)__builtin_trap();p+=k;n-=k;}}
static u32 decode(const u8*p){return (u32)p[0]<<24|(u32)p[1]<<16|(u32)p[2]<<8|p[3];}
static void encode(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static void flip(u8*p,u32 n){u32 i;for(i=0;i<n/2;i++){u8 v=p[i];p[i]=p[n-1-i];p[n-1-i]=v;}}
static u32 bits(f32 f){u32 value;copy(&value,&f,4);return value;}
static void set_float(f32*p,u32 bits){copy(p,&bits,4);}
static void point_word(u32 i,u32 bits){copy((u8*)&input.value+i*4,&bits,4);}
static u32 point_address(vertex*p){if(p==&input.value)return 0x81100040;error|=1;return 0;}
static void snapshot(u8*p){u32 i;copy(p,&input,80);for(i=0;i<3;i++)flip(p+16+i*4,4);
 encode(p+80,bits(D_800AB518));encode(p+84,bits(D_800AB51C));encode(p+88,bits(D_800AB520));encode(p+92,bits(D_800AB524));
 for(i=0;i<9;i++)encode(p+96+i*4,marks[i]);}
static void descriptor_bytes(u8*p,const CompanionBand151DC6A0*d){
 static const u8 halves[]={0,2,4,6,0x14,0x16,0x20,0x22};
 static const u8 words[]={8,12,16,0x18,0x1c,0x24,0x28,0x30,0x34,0x3c,0x44};
 static const u8 padding[]={0x2e,0x2f,0x3a,0x3b,0x41,0x42,0x43};u32 i;copy(p,d,72);
 for(i=0;i<sizeof(halves);i++)flip(p+halves[i],2);for(i=0;i<sizeof(words);i++)flip(p+words[i],4);
 for(i=0;i<sizeof(padding);i++)p[padding[i]]=0;
}
static void observe(u32 target,const u32*a,const CompanionBand151DC6A0*d){
 u32 i;if(calls>=9)__builtin_trap();encode(records[calls],target);
 for(i=0;i<8;i++)encode(records[calls]+4+i*4,a?a[i]:0);snapshot(records[calls]+36);
 if(d)descriptor_bytes(records[calls]+168,d);calls++;
}
static void effect(u32 target,void*descriptor){
 u32 i;marks[calls-1]=target^header[0]^(calls*0x1020304);
 if(target==0x150ada68&&(header[1]&1)){
  for(i=0;i<3;i++)point_word(i,0x7fc00001+header[0]+i);
  set_float(&D_800AB518,0xc3168000);set_float(&D_800AB51C,0xff800000);set_float(&D_800AB520,0x80000000);set_float(&D_800AB524,0x7fc12345);
 }
 if(target==0x15103254&&(header[1]&2)){
  for(i=0;i<3;i++)point_word(i,0x87654321+header[0]+i*0x1020304);
  set_float(&D_800AB51C,0x80000000);set_float(&D_800AB520,0x7f800000);set_float(&D_800AB524,0xc0e80000);
 }
 if(target==0x15150178&&(header[1]&4)){
  for(i=0;i<72;i++)((u8*)descriptor)[i]^=(header[0]+i)&255;
  for(i=0;i<3;i++)point_word(i,0xa1b2c3d4+i);
 }
}
s32 func_150ADA20(void){u32 value;if(integerIndex>=4)__builtin_trap();value=header[5+integerIndex++];observe(0x150ada20,0,0);effect(0x150ada20,0);return(s32)value;}
f32 func_150ADA68(void){f32 value;set_float(&value,header[9]);observe(0x150ada68,0,0);effect(0x150ada68,0);return value;}
void func_15103254(s16 a,u8 b,f32 c,vertex*d,u8 e,u8 f,s32 g){
 u32 args[8]={(u32)(s32)a,b,bits(c),point_address(d),e,f,(u32)g,0};observe(0x15103254,args,0);effect(0x15103254,0);
}
void func_15150178(void*descriptor,void*payload,s32 context,u8 channel,s32 extra){
 CompanionBand151DC6A0*d=descriptor;u32 home=0x40000+header[2];u32 a[8]={home-72,home-64,(u32)context,channel,(u32)extra,0,0,0};
 if(payload!=&d->position)error|=2;observe(0x15150178,a,d);effect(0x15150178,d);
}
void func_151D3F14(vertex*p,u8 group,s32 context){u32 a[8]={point_address(p),group,(u32)context,0,0,0,0,0};observe(0x151d3f14,a,0);effect(0x151d3f14,0);}
void func_15182670(u8 r,u8 g,u8 b,u8 alpha,s16 count,u8 mode,u8 group,s32 context){
 u32 a[8]={r,g,b,alpha,(u32)(s32)count,mode,group,(u32)context};observe(0x15182670,a,0);effect(0x15182670,0);
}
__attribute__((force_align_arg_pointer))void _start(void){u32 k,i,value;u8 before[132],answer[2300];
 for(k=0;k<CASE_COUNT;k++){
  read_all(header,40);read_all(before,132);if(header[1]&8)__builtin_trap();calls=integerIndex=error=0;zero(records,sizeof(records));
  copy(&input,before,80);for(i=0;i<3;i++)flip((u8*)&input.value+i*4,4);
  value=decode(before+80);set_float(&D_800AB518,value);value=decode(before+84);set_float(&D_800AB51C,value);
  value=decode(before+88);set_float(&D_800AB520,value);value=decode(before+92);set_float(&D_800AB524,value);
  for(i=0;i<9;i++)marks[i]=decode(before+96+i*4);
  invokeCompanion(&input.value,(u8)header[3],(s32)header[4]);
  encode(answer,error);encode(answer+4,calls);copy(answer+8,records,sizeof(records));snapshot(answer+2168);write_all(answer,2300);
 }
 __asm__ volatile("int $0x80"::"a"(1),"b"(0):"memory");__builtin_unreachable();
}
'''
def native_public(m,c):
    # Guest addresses sort globals first. Native wire order is explicit objects.
    return data(m,point(c)-16,80)+data(m,GLOBAL,16)+data(m,MARK,36)
def prepare():
    cases=[c for c in corpus() if not(c.stack_input or c.mutation&8)]
    selected=(O/'candidate-v20.c').read_text();start=selected.index('/* Submit the randomized point')
    end=selected.index('typedef struct {\n    vertex position;\n    f32 accumulator;',start)
    header=selected[:start]+'void func_151DC6A0(vertex *,u8,s32);\nvoid invokeCompanion(vertex *,u8,s32);\n'
    root='#include "native-types-v17.h"\n'+selected[start:end]
    caller='#include "native-types-v17.h"\n__attribute__((noinline))void invokeCompanion(vertex*p,u8 group,s32 context){void(*callback)(vertex*,u8,s32)=func_151DC6A0;callback(p,group,context);}\n'
    for name,text in {'native-types-v17.h':header,'native-root-v17.c':root,'native-caller-v17.c':caller,'native-harness-v17.c':HARNESS.replace('CASE_COUNT',str(len(cases)))}.items():
        p=O/name;assert not p.exists();p.write_text(text)
    inp=O/'native-input-v17.bin';exp=O/'native-expected-v17.bin';assert not inp.exists() and not exp.exists()
    with inp.open('wb') as f,exp.open('wb') as g:
        for c in cases:
            initial=fixture(c);m,calls,observations=reference(initial,c)
            f.write(struct.pack('<10I',c.seed,c.mutation,c.phase,U(c.group),U(c.context),*[rng(c,i) for i in range(4)],floating(c)))
            f.write(native_public(initial,c));g.write(struct.pack('>2I',0,9))
            assert len(calls)==9
            for (target,args),(target2,before,descriptor) in zip(calls,observations):
                assert target==target2
                # Convert the address-sorted reference public snapshot to object order.
                visible={a:b for a,b in zip(addresses(c),before)}
                payload=bytearray(72 if descriptor is None else descriptor)
                for offset in PADDING:payload[offset]=0
                g.write(struct.pack('>9I',target,*args,*([0]*(8-len(args))))+native_public(visible,c)+payload)
            g.write(native_public(m,c))
    assert exp.stat().st_size==len(cases)*RESULT
    return O/'native-root-v17.c',cases
def compile_run(opt,label,root):
    exe=O/label;assert not exe.exists()
    cmd=native_command(opt)+['-flto','-fstrict-aliasing','-Wstrict-aliasing=2','-Werror=lto-type-mismatch',str(root),str(O/'native-harness-v17.c'),str(O/'native-caller-v17.c'),'-o',str(exe)]
    q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    with (O/'native-input-v17.bin').open('rb') as inp:q=subprocess.run([str(exe)],stdin=inp,capture_output=True)
    (O/(label+'-output.bin')).write_bytes(q.stdout);(O/(label+'-run.log')).write_text(q.stderr.decode(errors='replace'))
    assert q.returncode==0,(label,q.returncode,q.stderr)
    return q.stdout
def main():
    dest=O/'native-v17.json';assert not dest.exists();root,cases=prepare();expected=(O/'native-expected-v17.bin').read_bytes()
    for opt in ('-O0','-O2','-O3'):
        actual=compile_run(opt,'native-v17-'+opt[1:],root)
        if actual!=expected:
            at=next((i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b),min(len(actual),len(expected)))
            raise AssertionError(('Native mismatch',opt,'case',at//RESULT,'offset',at%RESULT,actual[at:at+16].hex(),expected[at:at+16].hex(),len(actual),len(expected)))
    text=root.read_text();variants={
        'first-modulus':('first % 5 + 12','first % 4 + 12'),
        'second-modulus':('second % 56 + 200','second % 55 + 200'),
        'float-scale':('randomValue * 600.0f','randomValue * 601.0f'),
        'band-field':('descriptor.field04 = -64','descriptor.field04 = -63'),
        'flash-alpha':('first % 51 + 150','first % 51 + 149'),
        'flash-count':('second % 5 + 8','second % 5 + 9'),
        'missing-secondary':('    func_151D3F14(position, group, context);',''),
        'early-point-copy':('    descriptor.position = *position;','')}
    controls=[]
    for name,(old,new) in variants.items():
        assert text.count(old)==1,(name,old);changed=text.replace(old,new)
        if name=='early-point-copy':changed=changed.replace('    func_15103254(','    descriptor.position = *position;\n    func_15103254(',1)
        p=O/('native-control-v17-'+name+'.c');assert not p.exists();p.write_text(changed)
        assert compile_run('-O2','native-control-v17-'+name,p)!=expected,('Ineffective native mutation',name)
        controls.append(name)
    report=dict(passed=True,cases_per_profile=len(cases),profiles=['O0','O2','O3'],executions=len(cases)*3,
        compiled_semantic_controls=controls,all_controls_completed_normally=True,actual_SDK32_vertex_bytes=12,
        actual_descriptor_bytes=72,initialized_descriptor_bytes=65,padding_offsets_without_native_value_claim=list(PADDING),
        actual_point_object_and_fences_bytes=80,actual_typed_function_pointer='void (*)(vertex *, u8, s32)',
        all_six_provider_signatures_compatible=True,LTO_strict_aliasing_trapping_UBSan_and_type_mismatch_errors=True,
        full_public_bytes_calls_arguments_and_descriptor_qualified=True,
        descriptor_payload_pointer_identity_checked_before_numeric_address_canonicalization=True,
        all_copied_float_payload_bits_retained=True,arithmetic_domain='finite RNG fractions and finite live base; default RN',
        physical_incoming_home_and_stack_input_probes_guest_only=True,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
