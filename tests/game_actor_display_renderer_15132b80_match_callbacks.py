"""Execute all three original callback bodies and their repaired native C returns."""
from tools.tests.game_actor_display_renderer_15132b80_match_model import *
from tools.tests.test_game_projected_packet_draw import native_command
TEXTURE=0x15133EEC
def index(seed,n):return(seed*257+n*17+0x8001)&65535
def segment(seed,n):return(seed+3*n)&255
def priority(seed,n):return U(0xC1230000^seed*0x10203^n)
def initial_count(seed):return(0,1,2,255)[seed&3]
def mode(seed):return seed>>4&3
def initial(which,seed):
    c=Case(seed=seed,phase=(seed&1)*8);m=fixture(c)
    for p,n in((ACTOR-16,0x1020),(OUTPUT-16,0x1020)):
        for i in range(n):m[p+i]=(7*i+seed*13+0xA5)&255
    if which==0:
        put(m,ACTOR+0x170,index(seed,0),2);m[ACTOR+0x172]=segment(seed,0);put(m,ACTOR+0x174,priority(seed,0))
    elif which==1:
        put(m,ACTOR+0x174,index(seed,0),2);m[ACTOR+0x176]=segment(seed,0);put(m,ACTOR+0x178,priority(seed,0))
    else:
        m[ACTOR+0x170]=initial_count(seed)
        for n in range(255):put(m,ACTOR+0x174+n*8,index(seed,n),2);m[ACTOR+0x176+n*8]=segment(seed,n);put(m,ACTOR+0x178+n*8,priority(seed,n))
    return c,m
def texture_effect(m,which,seed,args,n):
    p=args[0];count=1+((seed+n)&1)
    for j in range(count):put(m,p+8*j,0xE2000000|args[1]);put(m,p+8*j+4,U(args[3]^(args[2]<<24)^j))
    if which==2 and n==0 and mode(seed)in(1,2):m[ACTOR+0x170]=1 if mode(seed)==1 else 3
    return U(p+8*count)
def reference_callback(initial,which,seed):
    m=dict(initial);p=OUTPUT;calls=[];n=0
    while which!=2 or n<m[ACTOR+0x170]:
        at=ACTOR+(0x170 if which==0 else 0x174)+(8*n if which==2 else 0)
        args=(p,read(m,at,2),m[at+2],read(m,at+4));calls.append((TEXTURE,args));p=texture_effect(m,which,seed,args,n);n=(n+1)&255
        if which!=2:break
    return m,calls,p
class CallbackMachine(FactoryOracle):
    def __init__(self,words,c,which,memory):
        self.which=which;self.seed=c.seed;super().__init__(words,memory,c,entry=CALLBACKS[which],arguments=(OUTPUT,ACTOR,U(0xABCD0000|c.seed)),s=SYMBOLS);self.before_f=self.f[:]
    def record_call(self,t):
        assert t==TEXTURE;args=tuple(map(U,self.arguments(4)));self.calls.append((t,args));self.events.append(('CALL',t,args))
    def hook(self,t):
        value=texture_effect(self.memory,self.which,self.seed,self.calls[-1][1],len(self.calls)-1)
        for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=value
HEADER=r'''#include <ultra64.h>
typedef Gfx *(*Callback)(Gfx*,u8*,s32);
Gfx *func_15133E84(Gfx*,u8*,s32);Gfx *func_15133EB8(Gfx*,u8*,s32);Gfx *func_15133FD8(Gfx*,u8*,s32);
Gfx *func_15133EEC(Gfx*,u16,u8,s32);
'''
DRIVER=r'''#include "callbacks-v24.h"
typedef struct{u16 index;u8 segment,pad;s32 priority;}Entry;
typedef struct{u8 prefix[0x170];u16 index;u8 segment,pad;s32 priority;}First;
typedef struct{u8 prefix[0x174];Entry first;}Second;
typedef struct{u8 prefix[0x170];u8 count,pad[3];Entry entries[255];}Many;
typedef union{First first;Second second;Many many;}Actor;
typedef struct{u8 before[16];Actor actor;u8 after[16];}Box;
typedef struct{u32 before[4];Gfx data[512];u32 after[4];}Arena;
static Box box;static Arena arena;static u8 originalActor[sizeof(Actor)];
static u32 seed,kind,observed,packets,wanted;
static Callback volatile indirect[3]={func_15133E84,func_15133EB8,func_15133FD8};
static u16 idx(u32 n){return(u16)(seed*257+n*17+0x8001);}
static u8 seg(u32 n){return(u8)(seed+3*n);}
static s32 pri(u32 n){return(s32)(0xC1230000u^seed*0x10203u^n);}
static u32 count0(void){const u32 counts[4]={0,1,2,255};return counts[seed&3];}
static u32 mode(void){return(seed>>4)&3;}
__attribute__((noreturn))static void fail(void){__asm__ volatile("int $0x80"::"a"(1),"b"(1));__builtin_unreachable();}
Gfx *func_15133EEC(Gfx*p,u16 index,u8 segment,s32 priority){u32 n,j;
 if(observed>=wanted||p!=arena.data+packets||index!=idx(observed)||segment!=seg(observed)||priority!=pri(observed))fail();
 n=1+((seed+observed)&1);for(j=0;j<n;j++){p[j].words.w0=0xE2000000u|index;p[j].words.w1=(u32)priority^((u32)segment<<24)^j;}
 if(kind==2&&observed==0&&(mode()==1||mode()==2))box.actor.many.count=(u8)(mode()==1?1:3);
 observed++;packets+=n;return p+n;}
__attribute__((used,noinline))static int run(void){u32 route,i,j,n,k,total;Gfx*answer;u8*actor;
 for(kind=0;kind<3;kind++)for(seed=0;seed<256;seed++)for(route=0;route<2;route++){
 for(i=0;i<sizeof(Actor);i++)((u8*)&box.actor)[i]=(u8)(7*i+seed*13+0xA5);
 for(i=0;i<16;i++)box.before[i]=box.after[i]=(u8)(0xB5+i);
 for(i=0;i<4;i++)arena.before[i]=arena.after[i]=0xC5D50000u+i;
 for(i=0;i<512;i++){arena.data[i].words.w0=0xA5A50000u^i;arena.data[i].words.w1=0x5A5A0000u^i;}
 if(kind==0){box.actor.first.index=idx(0);box.actor.first.segment=seg(0);box.actor.first.priority=pri(0);actor=(u8*)&box.actor.first;}
 else if(kind==1){box.actor.second.first.index=idx(0);box.actor.second.first.segment=seg(0);box.actor.second.first.priority=pri(0);actor=(u8*)&box.actor.second;}
 else{box.actor.many.count=(u8)count0();for(i=0;i<255;i++){box.actor.many.entries[i].index=idx(i);box.actor.many.entries[i].segment=seg(i);box.actor.many.entries[i].priority=pri(i);}actor=(u8*)&box.actor.many;}
 wanted=kind==2?count0():1;if(kind==2&&wanted&&(mode()==1||mode()==2))wanted=mode()==1?1:3;
 for(i=0;i<sizeof(Actor);i++)originalActor[i]=((u8*)&box.actor)[i];if(kind==2&&count0()&&(mode()==1||mode()==2))originalActor[0x170]=(u8)(mode()==1?1:3);
 observed=packets=0;
 if(route)answer=indirect[kind](arena.data,actor,(s32)(0xABCD0000u|seed));
 else if(kind==0)answer=func_15133E84(arena.data,actor,(s32)(0xABCD0000u|seed));
 else if(kind==1)answer=func_15133EB8(arena.data,actor,(s32)(0xABCD0000u|seed));
 else answer=func_15133FD8(arena.data,actor,(s32)(0xABCD0000u|seed));
 total=0;for(i=0;i<wanted;i++)total+=1+((seed+i)&1);if(observed!=wanted||packets!=total||answer!=arena.data+total)return 90;
 k=0;for(i=0;i<wanted;i++){n=1+((seed+i)&1);for(j=0;j<n;j++,k++)if(arena.data[k].words.w0!=(0xE2000000u|idx(i))||arena.data[k].words.w1!=((u32)pri(i)^((u32)seg(i)<<24)^j))return 91;}
 for(i=k;i<512;i++)if(arena.data[i].words.w0!=(0xA5A50000u^i)||arena.data[i].words.w1!=(0x5A5A0000u^i))return 92;
 for(i=0;i<sizeof(Actor);i++)if(originalActor[i]!=((u8*)&box.actor)[i])return 93;
 for(i=0;i<16;i++)if(box.before[i]!=(u8)(0xB5+i)||box.after[i]!=(u8)(0xB5+i))return 94;
 for(i=0;i<4;i++)if(arena.before[i]!=(0xC5D50000u+i)||arena.after[i]!=(0xC5D50000u+i))return 95;
 }return 0;}
__asm__(".text\n.globl _start\n_start:\nand $-16,%esp\ncall run\nmov %eax,%ebx\nmov $1,%eax\nint $0x80\n");
'''
def main():
    dest=O/'callbacks-v24.json';assert not dest.exists();count=runs=0;visited={n:set()for n in CALLBACKS};raw_words={};originals=[];raws=[];padded=[]
    for target in CALLBACKS:
        name='func_%08X'%target;truth=tuple(struct.unpack('>%dI'%((O/('original-'+name+'.bin')).stat().st_size//4),(O/('original-'+name+'.bin')).read_bytes()));raw=tuple(bound_blob(*payload(RAW,name),SYMBOLS));fit=tuple(bound_blob(*payload(O/'selected-v17-generated.o',name),SYMBOLS));assert fit==truth;originals.append(truth);raws.append(raw);padded.append(fit);raw_words[name]=sum(a==b for a,b in zip(truth,raw))
    for which in range(3):
        for seed in range(256):
            c,initial_memory=initial(which,seed);expected,calls,result=reference_callback(initial_memory,which,seed);machines=[]
            for words in(originals[which],raws[which],padded[which]):
                m=CallbackMachine(words,c,which,initial_memory).run();assert m.calls==calls and m.r[2]==result and public(m.memory)==public(expected),(which,seed)
                assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:];machines.append(m);runs+=1
            assert (machines[0].memory,machines[0].r,machines[0].calls,machines[0].trace)==(machines[2].memory,machines[2].r,machines[2].calls,machines[2].trace)
            visited[CALLBACKS[which]].update(p for p in machines[0].visits if CALLBACKS[which]<=p<CALLBACKS[which]+4*len(originals[which]));count+=1
    text=(O/'selected-v17.c').read_text();bodies=[]
    for target in CALLBACKS:a,b=function_span(text,'func_%08X'%target);bodies.append(text[a:b])
    source='#include "callbacks-v24.h"\n'+'\n'.join(bodies)+'\n'
    (O/'callbacks-v24.h').write_text(HEADER);(O/'callbacks-v24-positive.c').write_text(source);(O/'callbacks-v24-driver.c').write_text(DRIVER)
    controls={
      'wrong_first_return':('return func_15133EEC(arg0, *(u16 *)(arg1 + 0x170), *(u8 *)(arg1 + 0x172), *(s32 *)(arg1 + 0x174));','func_15133EEC(arg0, *(u16 *)(arg1 + 0x170), *(u8 *)(arg1 + 0x172), *(s32 *)(arg1 + 0x174)); return arg0;'),
      'wrong_second_return':('return func_15133EEC(arg0, *(u16 *)(arg1 + 0x174), *(u8 *)(arg1 + 0x176), *(s32 *)(arg1 + 0x178));','func_15133EEC(arg0, *(u16 *)(arg1 + 0x174), *(u8 *)(arg1 + 0x176), *(s32 *)(arg1 + 0x178)); return arg0;'),
      'wrong_first_index':('*(u16 *)(arg1 + 0x170)','(*(u16 *)(arg1 + 0x170) ^ 1u)'),
      'wrong_many_return':('    return arg0;','    return (Gfx *)0;'),
      'wrong_many_stride':('i = (i + 1) & 0xFF','i = (i + 2) & 0xFF'),
      'cached_many_count':('    while (i < entries[0]) {','    { s32 count = entries[0]; while (i < count) {')}
    results=[]
    for opt in('-O0','-O2','-O3'):
        flags=native_command(opt)+['-fstrict-aliasing','-Werror=lto-type-mismatch']+(['-flto']if opt!='-O0'else[])
        for label,change in[('positive',None),*controls.items()]:
            selected=O/'callbacks-v24-positive.c'
            if change:
                before,after=change;assert before in source,label;body=source.replace(before,after)
                if label=='cached_many_count':body=body.replace('    return arg0;','    }\n    return arg0;')
                selected=O/('callbacks-v24-'+label+'.c');selected.write_text(body)
            exe=O/('callbacks-v24-'+opt[1:]+'-'+label+'.exe');q=subprocess.run(flags+[str(selected),str(O/'callbacks-v24-driver.c'),'-o',str(exe)],cwd=R,capture_output=True,text=True);exe.with_suffix('.compile.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr)
            p=subprocess.run([str(exe)],capture_output=True,timeout=30);assert(p.returncode==0)==(label=='positive'),(opt,label,p.returncode);results.append(dict(profile=opt,label=label,exit=p.returncode))
    row=dict(passed=True,original_callback_cases=count,original_raw_padded_callback_runs=runs,all_original_callback_words_visited={hex(t):len(v)for t,v in visited.items()},raw_direct_words=raw_words,native_positive_entries=256*3*2*3,native_translation_units=2,native_profiles=['O0','O2-LTO','O3-LTO'],strict_aliasing_UBSan_and_fatal_LTO_types=True,all256_unsigned_metadata_bytes_high_halfwords_full_priority_words=True,live_loop_count_mutations_and_counts0_1_2_255=True,actual_three_repaired_C_bodies_executed=True,complete_typed_actor_and_output_bytes_and_canaries_checked=True,source_controls=len(controls),effective_control_runs=len(controls)*3,texture_provider_bounded_no_resource_or_GPU_claim=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
