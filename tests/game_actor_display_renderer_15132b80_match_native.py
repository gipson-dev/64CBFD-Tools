"""Four-TU native32 renderer with complete actor/output/helper representations."""
from tools.tests.game_actor_display_renderer_15132b80_match_model import *
from tools.tests.game_actor_display_renderer_15132b80_match_interfaces import header
from tools.tests.test_game_projected_packet_draw import native_command

HEADER=header()+r'''
typedef struct {u8 before[16];ActorRender15132B80 actor;u8 after[16];} GuardedActor;
typedef struct {u32 before[4];Gfx data[128];u32 after[4];} GuardedCommands;
extern GuardedActor box;extern GuardedCommands arena;
extern u8 palettes[2][65536],lightingActors[2][16];
extern ExtendedResource15F680 resource;extern ExtendedResourceNode15F680 node;
extern u32 marker,observed;extern const u8 *row;
extern const u8 native_vectors[],native_vectors_end[];
typedef char actor_layout[(sizeof(ActorRender15132B80)==384&&__builtin_offsetof(GuardedActor,actor)==16&&__builtin_offsetof(GuardedCommands,data)==16)?1:-1];
static inline u32 word(const u8*p){return(u32)p[0]|(u32)p[1]<<8|(u32)p[2]<<16|(u32)p[3]<<24;}
__attribute__((noreturn))void fail(void);
u32 encode(u32 value);Gfx *decode_leaf(u32 value);
void equal_actor(const u8*expected);void equal_output(const u8*expected);
'''
P=r'''#include "native-v21.h"
Gfx D_80083740[1],D_800838C0[1];u8 D_800BE9C0;
u32 encode(u32 v){u32 base=(u32)&box.actor;
 if(v-base<384)return 0x80010000u+(v-base);
 base=(u32)arena.data;if(v-base<=1024)return 0x80020000u+(v-base);
 base=(u32)palettes[0];if(v-base<65536)return 0x80400000u+(v-base);
 base=(u32)palettes[1];if(v-base<65536)return 0x80500000u+(v-base);
 if(v==(u32)&node)return 0x80040000u;if(v==(u32)&resource)return 0x80041000u;
 if(v==(u32)lightingActors[0])return 0x80050000u;if(v==(u32)lightingActors[1])return 0x80051000u;
 if(v==(u32)D_80083740)return 0x80083740u;if(v==(u32)D_800838C0)return 0x800838C0u;return v;}
Gfx *decode_leaf(u32 v){if(v-0x80400000u<65536)return(Gfx*)(palettes[0]+v-0x80400000u);if(v-0x80500000u<65536)return(Gfx*)(palettes[1]+v-0x80500000u);fail();}
void equal_actor(const u8*p){u32 i,v,b;for(i=0;i<384;i++){
 if(i>=0x7C&&i<0x80){v=encode((u32)box.actor.lightingActor);b=(v>>(8*(i-0x7C)))&255;}
 else if(i>=0x8C&&i<0x90){v=encode((u32)box.actor.resourceNode);b=(v>>(8*(i-0x8C)))&255;}
 else b=((const u8*)&box.actor)[i];if(b!=p[i])fail();}}
void equal_output(const u8*p){u32 i,v,op;for(i=0;i<256;i++){
 v=(i&1)?arena.data[i/2].words.w1:arena.data[i/2].words.w0;
 if(i&1){op=arena.data[i/2].words.w0;if(op==0xDB060020||op==0xDA380003||op==0xDE000000)v=encode(v);}
 if(v!=word(p+4*i))fail();}}
static Gfx *event(u32 t,Gfx*p,u32 count,const u32*args,u8*sync){
 const u8*e=row+2880+1472*observed;u32 i,n,seed=word(row+4),mode=word(row+8);ActorRender15132B80*x=&box.actor;
 if(observed++>=word(row+32)||word(e)!=t||word(e+4)!=count)fail();for(i=0;i<count;i++)if(args[i]!=word(e+8+4*i))fail();
 if(D_800BE9C0!=word(e+44)||marker!=word(e+48)||encode((u32)node.resource)!=word(e+52)||encode((u32)resource.data)!=word(e+56))fail();
 if(t==0x15142C10&&(!sync||*sync!=word(e+60)))fail();equal_actor(e+64);equal_output(e+448);
 n=1+(seed+(t>>2))%3;for(i=0;i<n;i++){p[i].words.w0=0xE1000000u|(t&65535);p[i].words.w1=seed*0x10203u+t+i;}marker^=t^seed;
 if((t==0x15133E84||t==0x15133EB8||t==0x15133FD8)&&(mode&1)){x->flags^=0x1800;x->alpha^=0x55;D_800BE9C0=(u8)(seed+1);}
 if(t==0x15142C10){*sync=0;if(mode&2){x->flags^=0x1800;x->lightingMode^=0xA5;x->lightingSlot^=0x55;x->extra=(s32)(0xF1234567u^seed);}}
 if(t==0x15142B7C&&(mode&4)){x->flags^=0x1800;x->lightingActor=lightingActors[1];}
 if(t==0x151462C8&&(mode&8)){D_800BE9C0=(u8)(seed+1);resource.data=decode_leaf(0x80508000u+seed*8);}
 return p+n;}
static Gfx*cb0(Gfx*p,u8*a,s32 v){u32 args[3]={encode((u32)p),encode((u32)a),(u32)v};return event(0x15133E84,p,3,args,0);}
static Gfx*cb1(Gfx*p,u8*a,s32 v){u32 args[3]={encode((u32)p),encode((u32)a),(u32)v};return event(0x15133EB8,p,3,args,0);}
static Gfx*cb2(Gfx*p,u8*a,s32 v){u32 args[3]={encode((u32)p),encode((u32)a),(u32)v};return event(0x15133FD8,p,3,args,0);}
ActorDrawCallback15132B80 D_800899A4[3]={cb0,cb1,cb2};
Gfx *func_15142C10(Gfx*p,s32 a,s32 b,s32 c,s32 d,u8*s){u32 args[6]={encode((u32)p),(u32)a,(u32)b,(u32)c,(u32)d,0x80070000u};return event(0x15142C10,p,6,args,s);}
Gfx *func_15142B7C(Gfx*p,u32 a,u32 b){u32 args[3]={encode((u32)p),a,b};return event(0x15142B7C,p,3,args,0);}
Gfx *func_151462C8(Gfx*p,GameLightingDescriptor*d,u8 m,u8*a,u8 slot,s16 view,struct17*pos,u8 f,s32 extra){u32 args[9]={encode((u32)p),encode((u32)d),m,encode((u32)a),slot,(u32)(s32)view,encode((u32)pos),f,(u32)extra};return event(0x151462C8,p,9,args,0);}
'''
D=r'''#include "native-v21.h"
GuardedActor box;GuardedCommands arena;u8 palettes[2][65536]__attribute__((aligned(16))),lightingActors[2][16];
ExtendedResource15F680 resource;ExtendedResourceNode15F680 node;u32 marker,observed;const u8*row;
void fail(void){__asm__ volatile("int $0x80"::"a"(1),"b"(1));__builtin_unreachable();}
typedef Gfx*(*Root)(Gfx*,void*,s16);static Root volatile indirect=func_15132B80;
__attribute__((used,noinline))static int run(void){u32 index,total,route,i,n,result;const u8*next;
 if(word(native_vectors)!=0x3338334E)return 90;total=word(native_vectors+4);row=native_vectors+8;
 for(index=0;index<total;index++){n=word(row);if(n!=2880+1472*word(row+32))return 91;next=row+n;
 for(route=0;route<2;route++){
 for(i=0;i<16;i++)box.before[i]=box.after[i]=(u8)(0xA5+i);for(i=0;i<4;i++)arena.before[i]=arena.after[i]=0xB5C50000u+i;
 for(i=0;i<384;i++)((u8*)&box.actor)[i]=row[64+i];for(i=0;i<256;i++)if(i&1)arena.data[i/2].words.w1=word(row+832+4*i);else arena.data[i/2].words.w0=word(row+832+4*i);
 box.actor.lightingActor=lightingActors[0];node.resource=&resource;box.actor.resourceNode=&node;resource.data=decode_leaf(word(row+40));marker=word(row+24);observed=0;D_800BE9C0=(u8)word(row+16);
 result=encode((u32)(route?indirect(arena.data,(u8*)&box.actor,(s16)word(row+12)):func_15132B80(arena.data,(u8*)&box.actor,(s16)word(row+12))));
 if(result!=0x80020000u+word(row+36)||observed!=word(row+32))return 92;
 if(D_800BE9C0!=word(row+20)||marker!=word(row+28)||encode((u32)resource.data)!=word(row+44)||node.resource!=&resource)return 93;
 equal_actor(row+448);equal_output(row+1856);
 for(i=0;i<16;i++)if(box.before[i]!=(u8)(0xA5+i)||box.after[i]!=(u8)(0xA5+i))return 94;
 for(i=0;i<4;i++)if(arena.before[i]!=(0xB5C50000u+i)||arena.after[i]!=(0xB5C50000u+i))return 95;
 }row=next;
 }return row!=native_vectors_end;}
__asm__(".text\n.globl _start\n_start:\nand $-16,%esp\ncall run\nmov %eax,%ebx\nmov $1,%eax\nint $0x80\n");
'''
def actor_representation(data):
    out=bytearray(data)
    for at in(0x60,0x7C,0x8C,0x128):out[at:at+4]=data[at:at+4][::-1]
    return bytes(out)
def commands_representation(data):return b''.join(data[i:i+4][::-1]for i in range(0,len(data),4))
def portable_cases():
    values=[replace(c,page=c.page&1,view=H(c.view),mode=c.mode&6,phase=0)for c in cases()if not c.alias and -1<=c.selector<=2]
    values +=[Case(seed=0 if alpha&1 else 255,flags=0x251000,alpha=alpha,selector=alpha%3,view=(-32768,-1,0,32767)[alpha%4],page=alpha&1,mode=15)for alpha in range(256)]
    return list(dict.fromkeys(values))
def main():
    assert json.loads((O/'interfaces-v20.json').read_bytes())['passed']
    replay(programs()[1])


def replay(words, direct=False):
    dest=O/'native-v21.json'
    assert not dest.exists()
    text=(O/'selected-v17.c').read_text();a,b=function_span(text,FN);root='#include "native-v21.h"\n'+text[a:b]+'\n'
    for n,s in(('native-v21.h',HEADER),('native-v21-root.c',root),('native-v21-providers.c',P),('native-v21-driver.c',D)):(O/n).write_text(s)
    rows=[]
    for c in portable_cases():
        m=check(words,c);expected,calls,snaps,result=reference(m.initial,c);assert c.alias==0 and c.selector in(-1,0,1,2)and c.view==H(c.view)and expected[PAGE]in(0,1)
        initial_actor=actor_representation(bytes(m.initial[ACTOR+i]for i in range(384)));final_actor=actor_representation(bytes(expected[ACTOR+i]for i in range(384)))
        initial_output=commands_representation(bytes(m.initial[OUTPUT+i]for i in range(1024)));final_output=commands_representation(bytes(expected[OUTPUT+i]for i in range(1024)))
        fields=[2880+1472*len(calls),c.seed,c.mode,U(c.view),m.initial[PAGE],expected[PAGE],read(m.initial,MARK),read(expected,MARK),len(calls),U(result-OUTPUT),read(m.initial,LINK1),read(expected,LINK1),384,1024,0,0];assert len(fields)==16
        row=bytearray(struct.pack('<16I',*map(U,fields))+initial_actor+final_actor+initial_output+final_output)
        for (target,args),snap in zip(calls,snaps):
            actor_bytes,command_bytes,page,link,leaf,mark,sync=snap;args=list(args)
            if target==ENV:args[5]=0x80070000
            prefix=[target,len(args),*args,*([0]*(9-len(args))),page,mark,link,leaf,0xFFFFFFFF if sync is None else sync];assert len(prefix)==16
            row+=struct.pack('<16I',*map(U,prefix))+actor_representation(actor_bytes)+commands_representation(command_bytes)
        assert len(row)==fields[0];rows.append(bytes(row))
    vectors=O/'native-vectors-v21.bin';assert not vectors.exists();vectors.write_bytes(struct.pack('<2I',0x3338334E,len(rows))+b''.join(rows))
    asm=O/'native-v21-vectors.s';asm.write_text('.section .rodata\n.balign 4\n.globl native_vectors\n.globl native_vectors_end\nnative_vectors:\n.incbin "'+vectors.as_posix()+'"\nnative_vectors_end:\n.section .note.GNU-stack,"",@progbits\n')
    controls={
      'wrong_visibility':('if (!(flags & 0x200000))','if (!(flags & 0x100000))'),
      'wrong_alpha_threshold':('actor->alpha < 255','actor->alpha < 254'),
      'early_alpha_read':('    ActorRender15132B80 *actor = (ActorRender15132B80 *)inputActor;','    ActorRender15132B80 *actor = (ActorRender15132B80 *)inputActor;\n    u8 rememberedAlpha = actor->alpha;'),
      'omit_late_lighting_flags':('    flags = actor->flags;\n    if (flags & 0x800)','    if (flags & 0x800)'),
      'wrong_lighting_extra':('actor->extra);','(actor->extra ^ 1));'),
      'missing_resource_indirection':('actor->resourceNode->resource->data','actor->resourceNode->resource'),
      'wrong_matrix_page':('actor->matrices[D_800BE9C0]','actor->matrices[D_800BE9C0 ^ 1u]'),
      'wrong_geometry_flags':(' | 5 | 0x200000',' | 4 | 0x200000')}
    if direct:
        controls['wrong_visibility'] = ('if (!(actor->flags & 0x200000))', 'if (!(actor->flags & 0x100000))')
        controls['wrong_geometry_flags'] = (' | 1 | 4 | 0x200000', ' | 4 | 0x200000')
        controls['omit_late_lighting_flags'] = ('    commands = func_15142B7C(', '    flags = actor->flags;\n    commands = func_15142B7C(')
    results=[]
    for opt in('-O0','-O2','-O3'):
        flags=native_command(opt)+['-fstrict-aliasing','-Werror=lto-type-mismatch']+(['-flto']if opt!='-O0'else[])
        for label,change in[('positive',None),*controls.items()]:
            selected=O/'native-v21-root.c'
            if change:
                before,after=change;assert before in root,label;body=root.replace(before,after)
                if direct and label == 'omit_late_lighting_flags':
                    assert body.count('    flags = actor->flags;') == 2
                    body = body.replace('    flags = actor->flags;\n    if (flags & 0x800)', '    if (flags & 0x800)')
                if label=='early_alpha_read':
                    needle='commands, 0, 0, 0, actor->alpha, &sync';assert body.count(needle)==1;body=body.replace(needle,'commands, 0, 0, 0, rememberedAlpha, &sync')
                selected=O/('native-v21-'+label+'.c');selected.write_text(body)
            exe=O/('native-v21-'+opt[1:]+'-'+label+'.exe');cmd=flags+[str(selected),str(O/'native-v21-providers.c'),str(O/'native-v21-driver.c'),str(asm),'-o',str(exe)]
            q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);(O/(exe.stem+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(opt,label,q.stderr)
            p=subprocess.run([str(exe)],capture_output=True,timeout=30);assert(p.returncode==0)==(label=='positive'),(opt,label,p.returncode,p.stderr);results.append(dict(profile=opt,label=label,exit=p.returncode))
    report=dict(passed=True,vectors=len(rows),native_positive_entries=len(rows)*6,profiles=['O0','O2-LTO','O3-LTO'],translation_units=4,SDK32_strict_aliasing_UBSan_and_fatal_LTO_types=True,complete_actor_and1024_output_bytes_initial_final_and_helper_snapshots=True,pointer_representations_explicitly_rebased_not_excluded=True,independently_original_guest_checked_portable_vectors=True,valid_callback_indices_and_matrix_slots_only=True,no_guest_global_alias_or_incoming_home_write_claim=True,provider_contracts_bounded_no_GPU_claim=True,source_controls=len(controls),effective_control_runs=len(controls)*3,vector_bytes=vectors.stat().st_size,vector_SHA256=sha(vectors),results=results,source_installed=direct and (C/SOURCE).read_text()==text,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='results'}),flush=True)
if __name__=='__main__':main()
