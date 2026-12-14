"""Full-byte SDK32 reset execution across four translation units and three profiles."""
from tools.tests.game_player_reset_150006e0_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command
import time
NATIVE_BYTES=LENGTH+160+12+256
HEADER_TEXT=r'''#ifndef RESET_NATIVE_H
#define RESET_NATIVE_H
#include <ultra64.h>
#include "functions.h"
#include "variables.h"
void func_150006E0(s32);void func_15000940(s32);u8 *func_1515D480(s32);
typedef union {struct104 value;u8 bytes[80];} NativeHeader;
typedef struct {
 struct17 positions[4];u8 flag30,pad31[7];struct200 items[4];u8 flag58,pad59[3];f32 near,far;u8 pad64[0x44];
 u8 first[4][3],padB4[4],second[4][3],third[3],padC7,fourth[3],flagCB,flagCC,padCD[0x43];
 u8 channels[4][2][8],pad150[0x200];s32 handles[4];u8 mode,rest361[0x11f];
} NativeState;
enum {B=1580,ROWS=ROWS_COUNT};
struct Row {u32 near,far,count,category,returns,mutation,rm,seed,calls,targets[5],args[5];u8 initial[B],final[B],snaps[5][B];};
extern const struct Row vectors[ROWS];extern const struct Row *current;
extern NativeState native_state;extern NativeHeader native_headers[2];extern u8 native_outputs[4][64];
extern u32 error,calls;void initialize(const struct Row *);void capture(u8 *);void invoke_direct(s32);extern void (*volatile registered)(s32);
#endif
'''
PROVIDER_TEXT=r'''#include "native.h"
NativeState native_state __attribute__((used,externally_visible));
NativeHeader native_headers[2];u8 native_outputs[4][64];s32 D_80082FA0;struct104 *D_800B0DF0;f32 D_800D3670;
const struct Row *current;u32 error,calls;
ALIASES
static void copy(u8*d,const u8*s,u32 n){for(u32 i=0;i<n;i++)d[i]=s[i];}
static void swap(u8*p,u32 n){for(u32 i=0;i<n/2;i++){u8 t=p[i];p[i]=p[n-1-i];p[n-1-i]=t;}}
static u32 get(const u8*p){return ((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void put(u8*p,u32 v){for(u32 i=0;i<4;i++)p[i]=(u8)(v>>(24-8*i));}
static f32 real(u32 v){union{u32 w;f32 f;}t;t.w=v;return t.f;}
static u32 bits(f32 v){union{u32 w;f32 f;}t;t.f=v;return t.w;}
static void endian_state(u8*p){for(u32 i=0;i<48;i+=4)swap(p+i,4);for(u32 i=0x38;i<0x58;i+=4)swap(p+i,4);swap(p+0x5c,4);swap(p+0x60,4);for(u32 i=0x350;i<0x360;i+=4)swap(p+i,4);}
static void endian_header(u8*p){swap(p,2);swap(p+2,2);swap(p+0x16,2);swap(p+0x1a,2);}
void initialize(const struct Row*r){current=r;calls=error=0;copy((u8*)&native_state,r->initial,0x480);endian_state((u8*)&native_state);
 for(u32 i=0;i<2;i++){copy(native_headers[i].bytes,r->initial+0x480+i*80,80);endian_header(native_headers[i].bytes);}
 const u8*p=r->initial+0x520;D_80082FA0=(s32)get(p);u32 ptr=get(p+4);if(ptr!=0x30000)error=42;D_800B0DF0=&native_headers[0].value;D_800D3670=real(get(p+8));
 for(u32 i=0;i<4;i++)copy(native_outputs[i],p+12+i*64,64);
}
void capture(u8*out){copy(out,(u8*)&native_state,0x480);endian_state(out);for(u32 i=0;i<2;i++){copy(out+0x480+i*80,native_headers[i].bytes,80);endian_header(out+0x480+i*80);}
 u8*p=out+0x520;put(p,(u32)D_80082FA0);u32 ptr=D_800B0DF0==&native_headers[0].value?0x30000:D_800B0DF0==&native_headers[1].value?0x32000:0;if(!ptr)error=42;put(p+4,ptr);put(p+8,bits(D_800D3670));
 for(u32 i=0;i<4;i++)copy(p+12+i*64,native_outputs[i],64);
}
static void record(u32 target,u32 arg){u8 observed[B];capture(observed);if(calls>=current->calls||calls>=5){error=42;return;}
 if(current->targets[calls]!=target||current->args[calls]!=arg)error=42;
 for(u32 i=0;i<B;i++)if(observed[i]!=current->snaps[calls][i])error=42;calls++;
}
void func_15000940(s32 category){record(0x15000940,(u32)category);put((u8*)&native_state+0x470,(u32)category+0x940);
 if(current->mutation&1){native_headers[0].value.unk0=0x55aa;native_headers[0].value.unk2=0x7fff;D_800B0DF0=&native_headers[1].value;native_state.near=123.25f;}
 if(current->mutation&2)D_80082FA0=((s32)current->count+3)%6-2;
}
u8 *func_1515D480(s32 mode){record(0x1515d480,(u32)mode);u32 n=calls-1;put((u8*)&native_state+0x450+4*n,(n<<24)^current->seed);
 if((current->mutation&4)&&n==1)D_80082FA0=(s32)current->count>1?0:3;
 if(current->mutation&8)native_state.mode=(u8)(current->seed+n*73);
 u32 value=current->returns==0?0:current->returns==1?0x50000+(n-1)*0x8000:current->returns==2?0x80000000+n:0xffffffff;
 return (u8*)value;
}
'''
HARNESS_TEXT=r'''#include "native.h"
static void finish(u32 code){__asm__ volatile("int $0x80"::"a"(1),"b"(code));__builtin_unreachable();}
void _start(void){u8 observed[B];static const u32 rounding[4]={0,3,2,1};
 for(u32 i=0;i<ROWS;i++)for(u32 entry=0;entry<2;entry++){
  const struct Row*r=&vectors[i];initialize(r);u32 csr=0x1f80|(rounding[r->rm]<<13);__asm__ volatile("ldmxcsr %0"::"m"(csr));
  if(entry)registered((s32)r->category);else invoke_direct((s32)r->category);
  __asm__ volatile("stmxcsr %0":"=m"(csr));if((csr&0x3f)||((csr>>13)&3)!=rounding[r->rm])error=42;
  capture(observed);if(calls!=r->calls)error=42;for(u32 b=0;b<B;b++)if(observed[b]!=r->final[b])error=42;
  if(error)finish(42);
 }finish(0);
}
'''
ALIASES_MAP={'D_800D9AC0':0,'D_800D9AF0':0x30,'D_800D9AF8':0x38,'D_800D9B18':0x58,'D_800D9B1C':0x5c,'D_800D9B20':0x60,'D_800D9B68':0xa8,'D_800D9B78':0xb8,'D_800D9B84':0xc4,'D_800D9B88':0xc8,'D_800D9B8B':0xcb,'D_800D9B8C':0xcc,'D_800D9BD0':0x110,'D_800D9E10':0x350,'D_800D9E20':0x360}
def body():
    s=(O/'selected-v13.c').read_text();a=s.index('void func_150006E0(s32 category) {');return s[a:]
def pack(c,m):return b''.join(snapshot(m,c))
def corpus():
    rows=[Case(near=(0,65535)[edge],far=(32768,65535)[edge],count=n,returns=k,rm=rm,seed=i) for i,(n,k,rm,edge) in enumerate(itertools.product((-2,-1,0,1,2,3),range(4),range(4),range(2)))]
    rows +=[Case(near=17,far=65535,count=n,mutation=e,rm=rm,seed=19) for n,e,rm in itertools.product((0,3),(1,2,4,8,15),range(4))]
    rows +=[Case(count=1,mutation=8,seed=i) for i in (0,1,127,128,182,254,255)]
    return rows
def main():
    dest=O/'native-v18.json';out=O/'native-v18';assert not dest.exists() and not out.exists();assert json.loads((O/'guest-v17.json').read_bytes())['passed'];out.mkdir();rows=corpus();start=time.monotonic();blob=bytearray();program=streams()[0]
    for c in rows:
        check(program,c);initial=fixture(c);r=Reference(initial,c).run();assert len(r.calls)<=5;values=[c.near,c.far,U(c.count),U(c.category),c.returns,c.mutation,c.rm,c.seed,len(r.calls)]
        values +=[x[0] for x in r.calls]+[0]*(5-len(r.calls));values +=[x[1][0] for x in r.calls]+[0]*(5-len(r.calls));blob+=struct.pack('<19I',*values)
        for m in (initial,r.m):part=pack(c,m);assert len(part)==NATIVE_BYTES;blob+=part
        for snap in r.snaps:part=b''.join(snap);assert len(part)==NATIVE_BYTES;blob+=part
        blob+=bytes((5-len(r.snaps))*NATIVE_BYTES)
    (out/'vectors.bin').write_bytes(blob);assert len(blob)==len(rows)*(76+7*NATIVE_BYTES)
    header=HEADER_TEXT.replace('ROWS_COUNT',str(len(rows)))
    specs={'state_size':'sizeof(NativeState)==0x480','header_size':'sizeof(NativeHeader)==80','row_size':'sizeof(struct Row)=='+str(76+7*NATIVE_BYTES),'root':'__builtin_types_compatible_p(__typeof__(func_150006E0),void(s32))','palette':'__builtin_types_compatible_p(__typeof__(func_15000940),void(s32))','allocator':'__builtin_types_compatible_p(__typeof__(func_1515D480),u8*(s32))','count':'__builtin_types_compatible_p(__typeof__(D_80082FA0),s32)','position_size':'sizeof(struct17)==12','item_size':'sizeof(struct200)==8','header_near':'__builtin_offsetof(struct104,unk0)==0','header_far':'__builtin_offsetof(struct104,unk2)==2','header_palette':'__builtin_offsetof(struct104,unk29)==0x29','clear_first_size':'sizeof(D_800D9B68)==12','clear_second_size':'sizeof(D_800D9B78)==12','channels_stride':'sizeof(D_800D9BD0[0])==16','handle_width':'sizeof(D_800D9E10[0])==4'}
    for field,at in dict(positions=0,flag30=0x30,items=0x38,flag58=0x58,near=0x5c,far=0x60,first=0xa8,second=0xb8,third=0xc4,fourth=0xc8,flagCB=0xcb,flagCC=0xcc,channels=0x110,handles=0x350,mode=0x360).items():specs['offset_'+field]='__builtin_offsetof(NativeState,'+field+')=='+str(at)
    pins=lambda flip='':''.join('typedef char pin_'+k+'[(%s)?1:-1];\n'%('!('+v+')' if k==flip else v) for k,v in specs.items())
    (out/'native.h').write_text(header+pins());aliases='\n'.join('__asm__(".globl '+n+'\\n.set '+n+', native_state+'+str(at)+'\\n");' for n,at in ALIASES_MAP.items());(out/'providers.c').write_text(PROVIDER_TEXT.replace('ALIASES',aliases));(out/'harness.c').write_text(HARNESS_TEXT);(out/'entry.c').write_text('#include "native.h"\nvoid invoke_direct(s32 c){func_150006E0(c);}\nvoid (*volatile registered)(s32)=func_150006E0;\n')
    (out/'vectors.S').write_text('.section .rodata\n.balign 4\n.globl vectors\n.type vectors,@object\nvectors:\n.incbin "'+str(out/'vectors.bin')+'"\n.size vectors,.-vectors\n.section .note.GNU-stack,"",@progbits\n')
    base=body();controls={'positive':base,'signed-near':base.replace('D_800D9B1C = D_800B0DF0->unk0;','D_800D9B1C = (s16)D_800B0DF0->unk0;'),'wrong-far':base.replace('D_800D9B20 = D_800B0DF0->unk2;','D_800D9B20 = D_800B0DF0->unk0;'),'nonzero-clear':base.replace('D_800D9B68[j][i] = 0;','D_800D9B68[j][i] = 1;'),'wrong-mode':base.replace('D_800D9E20 = 11;','D_800D9E20 = 10;'),'wrong-handle':base.replace('(s32)func_1515D480(D_800D9E20);','((s32)func_1515D480(D_800D9E20)) ^ 1;'),'wrong-marker':base.replace('D_800D9AC0[i].unk0 = -1.0f;','D_800D9AC0[i].unk0 = 1.0f;'),'wrong-final-flag':base.replace('D_800D9B18 = 0;','D_800D9B18 = 1;'),'missing-last-allocation':base.replace('i <= D_80082FA0','i < D_80082FA0',1)}
    assert len(set(controls.values()))==len(controls);runs=[]
    for opt in ('-O0','-O2','-O3'):
        flags=native_command(opt)+['-fno-builtin','-fstrict-aliasing','-Werror=lto-type-mismatch'];flags+=[] if opt=='-O0' else ['-flto']
        for label,source in controls.items():
            p=out/(opt[1:]+'-'+label+'.c');p.write_text('#include "native.h"\n'+source);exe=p.with_suffix('.elf');cmd=flags+[str(p),str(out/'providers.c'),str(out/'entry.c'),str(out/'harness.c'),str(out/'vectors.S'),'-o',str(exe)]
            q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr[-3500:])
            q=subprocess.run([str(exe)],cwd=R,capture_output=True);assert q.returncode==(0 if label=='positive' else 42),(opt,label,q.returncode,q.stdout,q.stderr);runs.append(dict(profile=opt,label=label,exit=q.returncode))
    good=bad=0
    for opt in ('-O0','-O2'):
        for label in ('positive',*specs):
            p=out/('SDK-'+opt[1:]+'-'+label+'.c');p.write_text(header+pins(label)+body());q=subprocess.run(native_command(opt)+['-fno-builtin','-c',str(p),'-o',str(p.with_suffix('.o'))],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            if label=='positive':assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;good+=1
            else:assert q.returncode!=0 and q.stderr,label;bad+=1
    row=dict(passed=True,vectors=len(rows),positive_entries=len(rows)*6,source_translation_units=4,profiles=['O0','O2-LTO','O3-LTO'],SDK32_strict_aliasing_UBSan_fatal_LTO_types=True,all_four_RM=True,complete1580_bytes_and_every_helper_snapshot_compared=True,all_original_C_padding_bytes_retained_no_exclusions=True,pointer_returning_s32_provider_and_void_category_ABI=True,opaque_guest_pointer_handles_bit_preserved=True,all_vectors_checked_against_original_guest=True,SDK_quiet_compiles=good,SDK_type_size_offset_rejections=bad,effective_C_controls=24,providers_bounded_original_helpers_guest_only=True,elapsed_seconds=round(time.monotonic()-start,2),runs=runs,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items() if k!='runs'}),flush=True)
if __name__=='__main__':main()
