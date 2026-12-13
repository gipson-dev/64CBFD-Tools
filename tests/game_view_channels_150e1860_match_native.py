"""SDK32 cross-TU C, guest-checked vectors, strict aliases and semantic controls."""
from tools.tests.game_view_channels_150e1860_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START

HEADER=r'''#include <ultra64.h>
#include "structs.h"
typedef char sdk_layout[(sizeof(void*)==4&&sizeof(s32)==4&&sizeof(f32)==4&&sizeof(struct108)==0x9A0&&__builtin_offsetof(struct108,unk84)==0x84&&__builtin_offsetof(struct108,unk7B4)==0x7B4)?1:-1];
typedef union {u32 word;f32 number;} FloatBits;
typedef struct {u32 target,args[6],before[22];} Step;
typedef struct {u32 replies[5],flags,dt,current[4],velocity[4],colors[4],mode,stepStart,stepCount,final[22];} Row;
extern const Step steps[];extern const Row rows[];extern const u32 rowCount;
extern struct108 view;extern u32 rowIndex,stepIndex,queryIndex,smoothIndex,submitIndex,bad;
extern f32 D_80088990[4],D_800889A0[4],D_800889B0[4];
extern s32 D_800889C0[4],D_800889D0[4];
void func_150E1860(struct108*);
void compare(const u32*);u32 globalWord(u32);void setGlobal(u32,u32);
static inline u32 raw(f32 v){FloatBits x;x.number=v;return x.word;}
static inline f32 number(u32 v){FloatBits x;x.word=v;return x.number;}
static inline void check(int yes){if(!yes)bad=1;}
'''

PROVIDERS=r'''#include "native-v17.h"
static u32 address(f32*p){u32 i;for(i=0;i<4;i++){if(p==&D_80088990[i])return 0x80088990u+4*i;if(p==&D_800889B0[i])return 0x800889B0u+4*i;}bad=1;return 0;}
u32 globalWord(u32 i){if(i<4)return raw(D_80088990[i]);if(i<8)return raw(D_800889A0[i-4]);if(i<12)return raw(D_800889B0[i-8]);if(i<16)return(u32)D_800889C0[i-12];return(u32)D_800889D0[i-16];}
void setGlobal(u32 i,u32 w){if(i<4)D_80088990[i]=number(w);else if(i<8)D_800889A0[i-4]=number(w);else if(i<12)D_800889B0[i-8]=number(w);else if(i<16)D_800889C0[i-12]=(s32)w;else D_800889D0[i-16]=(s32)w;}
void compare(const u32*w){u32 i;check((u32)view.unk84==w[0]&&raw(view.unk7B4)==w[1]);for(i=0;i<20;i++)check(globalWord(i)==w[2+i]);}
static void call(u32 t,const u32*a,u32 n){u32 i;const Row*r=&rows[rowIndex];check(stepIndex<r->stepCount);if(bad)return;const Step*s=&steps[r->stepStart+stepIndex++];check(t==s->target);compare(s->before);for(i=0;i<n;i++)check(a[i]==s->args[i]);}
s32 func_1509BE40(s32 count,...){
 __builtin_va_list va;u32 a[4],p;const Row*r=&rows[rowIndex];
 __builtin_va_start(va,count);a[0]=(u32)count;a[1]=__builtin_va_arg(va,u32);a[2]=__builtin_va_arg(va,u32);a[3]=__builtin_va_arg(va,u32);__builtin_va_end(va);
 call(0x1509BE40,a,4);++queryIndex;check(queryIndex<=5);if(bad)return 0;
 if(r->mode&1){view.unk84^=(s32)0xF0F0FFFFu;view.unk7B4=.125f*(f32)queryIndex;if(queryIndex<4){p=12+queryIndex;setGlobal(p,globalWord(p)^0x11u);p=16+queryIndex-1;setGlobal(p,globalWord(p)^0x20u);}}
 return(s32)r->replies[queryIndex-1];
}
void func_150495B0(f32*p,f32 target,f32*v,f32 strength,f32 damping,f32 dt){
 const Row*r=&rows[rowIndex];u32 a[6]={address(p),raw(target),address(v),raw(strength),raw(damping),raw(dt)};
 call(0x150495B0,a,6);++smoothIndex;check(smoothIndex<=4);if(bad)return;
 *p=number(r->colors[smoothIndex-1]);*v=(f32)smoothIndex;
 if(r->mode&2){view.unk7B4=.25f*(f32)smoothIndex;view.unk84^=0x108;D_800889A0[smoothIndex-1]=-(f32)smoothIndex;}
}
void func_1509BFB0(s32 count,s32 key,s32 command,...){
 __builtin_va_list va;u32 a[4],j;const Row*r=&rows[rowIndex];
 __builtin_va_start(va,command);a[0]=(u32)count;a[1]=(u32)key;a[2]=(u32)command;a[3]=__builtin_va_arg(va,u32);__builtin_va_end(va);
 call(0x1509BFB0,a,4);++submitIndex;check(submitIndex<=4);if(bad)return;
 if(r->mode&4){view.unk84^=(s32)0x80000001u;for(j=0;j<4;j++)D_80088990[j]=17.25f+31.f*(f32)submitIndex+(f32)j;}
}
'''

DRIVER=r'''#include "native-v17.h"
struct108 view;u32 rowIndex,stepIndex,queryIndex,smoothIndex,submitIndex,bad;
f32 D_80088990[4],D_800889A0[4],D_800889B0[4];s32 D_800889C0[4],D_800889D0[4];
static void(*table[36])(struct108*)={[35]=func_150E1860};
static void(*volatile callback)(struct108*)=func_150E1860;
static int run(void){
 u32 i,route;for(rowIndex=0;rowIndex<rowCount;rowIndex++)for(route=0;route<3;route++){
  const Row*r=&rows[rowIndex];stepIndex=queryIndex=smoothIndex=submitIndex=bad=0;
  for(i=0;i<sizeof(view);i++)((u8*)&view)[i]=(u8)(i*19+0xA5);
  view.unk84=(s32)r->flags;view.unk7B4=number(r->dt);
  for(i=0;i<4;i++){D_80088990[i]=number(r->current[i]);D_800889A0[i]=(f32)(12+22*i);D_800889B0[i]=number(r->velocity[i]);D_800889C0[i]=(s32)(0x4010+16*i);D_800889D0[i]=(s32)(0x3010+16*i);}
  if(route==0)func_150E1860(&view);else if(route==1)table[35](&view);else callback(&view);
  compare(r->final);check(stepIndex==r->stepCount&&queryIndex==5&&smoothIndex==4&&submitIndex==4);
  for(i=0;i<sizeof(view);i++)if(!(i>=0x84&&i<0x88)&&!(i>=0x7B4&&i<0x7B8))check(((u8*)&view)[i]==(u8)(i*19+0xA5));
  if(bad)return 1;
 }return 0;
}
'''

def vectors():
    replies=list(itertools.product((0,1),repeat=5))+[(0xFFFFFFFF,2,0x80000000,1,0xFFFFFFFF)]
    cases=[Case(replies=q,flags=f,mode=mode)for q,f,mode in itertools.product(replies,(0,0xFFFFFFFF,0x13579BDF),(0,1,2,4,7))]
    values=(0,0x80000000,bits(-.5),bits(63.75),bits(192.),bits(255.),bits(256.),bits(511.5),bits(2147483648.),bits(4294967040.))
    cases +=[Case(colors=(v,)*4,mode=mode)for v,mode in itertools.product(values,(0,7))]
    rows=[];steps=[];truth=streams()[1]
    for c in cases:
        m=check(truth,c);final,calls,observations=reference(m.initial,c);start=len(steps)
        for(t,args),before in zip(calls,observations):steps.append((t,list(args)+[0]*(6-len(args)),before))
        rows.append((c,start,len(calls),snapshot(final)))
    arr=lambda values:'{'+','.join('0x%Xu'%u32(v)for v in values)+'}'
    text='#include "native-v17.h"\nconst Step steps[]={'+','.join('{0x%Xu,%s,%s}'%(t,arr(a),arr(s))for t,a,s in steps)+'};\n'
    text+='const Row rows[]={'+','.join('{%s,0x%Xu,0x%Xu,%s,%s,%s,%du,%du,%du,%s}'%(arr(c.replies),c.flags,c.dt,arr(c.current),arr(c.velocity),arr(c.colors),c.mode,start,n,arr(final))for c,start,n,final in rows)+'};\n'
    text+='const u32 rowCount=%du;\n'%len(cases)
    p=O/'native-vectors-v17.c';assert not p.exists();p.write_text(text)
    return len(cases)

def main():
    dest=O/'native-v17.json';assert not dest.exists()
    for n in('objects-v14','boundaries-v15'):assert json.loads((O/(n+'.json')).read_bytes())['passed']
    count=vectors();source=(O/'candidate-v7-0-implicit.c').read_text()
    files={'native-v17.h':HEADER,'native-providers-v17.c':PROVIDERS,'native-driver-v17.c':DRIVER+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)')}
    for name,code in files.items():p=O/name;assert not p.exists();p.write_text(code)
    controls={
        'query-count':source.replace('func_1509BE40(1, *query','func_1509BE40(2, *query'),
        'query-truth':source.replace('if (func_1509BE40(1, *query, 6, 0x9000))','if (func_1509BE40(1, *query, 6, 0x9000) == 1)'),
        'channel-count':source.replace('&D_800889D0[4]','&D_800889D0[3]'),
        'active-target':source.replace('192.0f','193.0f'),
        'active-mask':source.replace('0x80021010','0x80021000'),
        'disabled-mask':source.replace('0x7FFDEFFF','0x7FFFFFFF'),
        'delta-field':source.replace('view->unk7B4','view->unk7B8'),
        'smoothing-strength':source.replace('velocity, 4.0f','velocity, 5.0f'),
        'published-width':source.replace('(u8)(u32)*current','(u16)(u32)*current'),
        'final-query-mask':source.replace('0x403D, 6, 0x2000','0x403D, 6, 0x2001'),
    }
    profiles={};effective=[]
    jobs=[('O0',source,'-O0',False),('O2-LTO',source,'-O2',True),('O3-LTO',source,'-O3',True)]+[(n,b,'-O2',True)for n,b in controls.items()]
    for name,body,opt,lto in jobs:
        if name in controls:assert body!=source,name
        p=O/('native-selected-v17-'+name+'.c');exe=p.with_suffix('.exe');p.write_text(body+'\n#include "native-v17.h"\n')
        cmd=native_command(opt)+['-fstrict-aliasing','-fsanitize=float-cast-overflow','-Werror=lto-type-mismatch']+(['-flto']if lto else[])
        cmd +=[str(p),str(O/'native-providers-v17.c'),str(O/'native-driver-v17.c'),str(O/'native-vectors-v17.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/('native-compile-v17-'+name+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(name,q.stdout+q.stderr)
        q=subprocess.run([str(exe)],cwd=R,capture_output=True,text=True);(O/('native-run-v17-'+name+'.json')).write_text(json.dumps(dict(exit_code=q.returncode,stdout=q.stdout,stderr=q.stderr))+'\n')
        if name in controls:assert q.returncode!=0,name;effective.append(name)
        else:assert q.returncode==0 and not(q.stdout or q.stderr),(name,q.returncode,q.stderr);profiles[name]=dict(vectors=count,calls=count*3,separate_translation_units=4,SDK_struct_and_scalar_layout_pins=True,strict_aliasing=True,UBSan=True,float_cast_sanitizer=True,fatal_LTO_type_checks=lto)
        print(json.dumps(dict(profile_or_control=name,exit=q.returncode)),flush=True)
    row=dict(passed=True,profiles=profiles,vectors=count,total_positive_calls=count*9,call_routes=['direct','typed callback table','volatile callback'],actual_assembly_dispatcher_qualified_separately=True,native_does_not_assume_global_adjacency=True,all20_global_words_and_full_view_canaries=True,all13_call_boundary_snapshots=True,pointer_tokens_follow_exact_object_identity_checks=True,effective_source_controls=effective,vectors_SHA256=sha(O/'native-vectors-v17.c'),native_cast_domain='finite -1 < values < 2^32',invalid_conversions_guest_only=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
