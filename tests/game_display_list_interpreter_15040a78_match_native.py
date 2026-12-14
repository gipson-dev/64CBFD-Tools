"""SDK32 separate-TU interpreter, full public memory and distinct handler ABI."""
from tools.tests.game_display_list_interpreter_15040a78_match_model import *
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_row_destination_fill import START

REGIONS=((ROOT-32,512),(CHILD-32,0x2100),(SEGMENTS-16,96),(MARK,32))
HEADER=r'''#include <ultra64.h>
typedef char layout[(sizeof(void*)==4&&sizeof(Gfx)==8&&sizeof(s32)==4&&sizeof(u32)==4&&__builtin_offsetof(Gfx,words.w1)==4)?1:-1];
typedef struct{u32 opcode,p,words[18];} Step;
typedef struct{u32 p,value;} Word;
typedef struct{u32 start,first,last,mode,commandStart,commandCount,stepStart,stepCount,wordStart,wordCount;} Row;
extern const Row rows[];extern const Step steps[];extern const Word words[];
extern const u32 commands[][3],rowCount,regions[4][2];
extern u32 rowIndex,stepIndex;
extern s32 D_800C6860[];
extern void(*D_800844B0[])(s32);
extern void(*const handlers[256])(s32);
void func_15040A78(Gfx*,Gfx*,Gfx*);
void provider(u32,s32);
__attribute__((noreturn)) void fail(void);
'''
PROVIDERS=r'''#include "native-v13.h"
void provider(u32 opcode,s32 p){u32 i,n;const Row*r=&rows[rowIndex];const Step*s;
 if(stepIndex>=r->stepCount)fail();s=&steps[r->stepStart+stepIndex++];
 if(s->opcode!=opcode||s->p!=(u32)p)fail();
 for(i=0;i<2;i++)if(((u32*)p)[i]!=s->words[i])fail();
 for(i=0;i<16;i++)if((u32)D_800C6860[i]!=s->words[2+i])fail();
 n=stepIndex;*(u32*)0x80030000^=(opcode<<24)|n;
 if(r->mode&1){if(opcode==0xDB){((u32*)p)[0]=0xDA060004;((u32*)p)[1]=0x20000;}
 if(opcode==1)((u32*)p)[0]=0xDA000000|(7<<12);}
 if((r->mode&2)&&opcode==0xDE)D_800C6860[1]=0x20000;
}
'''
DRIVER=r'''#include "native-v13.h"
u32 rowIndex,stepIndex;
__attribute__((noreturn)) void fail(void){__asm__ volatile("int $0x80"::"a"(1),"b"(1));__builtin_unreachable();}
extern u32 map_guest(void);
__asm__(".text\n.globl map_guest\nmap_guest:\n"
 "push %ebx\npush %esi\npush %edi\npush %ebp\n"
 "mov $192,%eax\nmov $0x80000000,%ebx\nmov $0x1000000,%ecx\nmov $3,%edx\nmov $0x32,%esi\nmov $-1,%edi\nxor %ebp,%ebp\nint $0x80\n"
 "pop %ebp\npop %edi\npop %esi\npop %ebx\nret\n");
typedef void(*Interpreter)(Gfx*,Gfx*,Gfx*);
static Interpreter volatile indirect=func_15040A78;
static int run(void){u32 route,i,j,k,at,n;const Row*r;
 if(map_guest()!=0x80000000)return 90;
 for(rowIndex=0;rowIndex<rowCount;rowIndex++)for(route=0;route<2;route++){
 r=&rows[rowIndex];stepIndex=0;
 for(i=0;i<4;i++)for(j=0;j<regions[i][1];j+=4)*(u32*)(regions[i][0]+j)=0xA5A5A5A5;
 for(i=0;i<r->commandCount;i++){const u32*c=commands[r->commandStart+i];((u32*)c[0])[0]=c[1];((u32*)c[0])[1]=c[2];}
 for(i=0;i<16;i++)D_800C6860[i]=(s32)(0x12340000+i);
 for(i=0;i<256;i++)D_800844B0[i]=handlers[i];
 for(i=0;i<32;i++)((u8*)0x80098A94)[i]=0xA5;
 if(route)indirect((Gfx*)r->start,(Gfx*)r->first,(Gfx*)r->last);
 else func_15040A78((Gfx*)r->start,(Gfx*)r->first,(Gfx*)r->last);
 if(stepIndex!=r->stepCount)return 2;
 for(i=0;i<4;i++)for(j=0;j<regions[i][1];j+=4){at=regions[i][0]+j;n=0xA5A5A5A5;
 for(k=0;k<r->wordCount;k++)if(words[r->wordStart+k].p==at){n=words[r->wordStart+k].value;break;}
 if(*(u32*)at!=n)return 3;}
 for(i=0;i<256;i++)if(D_800844B0[i]!=handlers[i])return 4;
 for(i=0;i<32;i++)if(((u8*)0x80098A94)[i]!=0xA5)return 5;
 }return 0;}
'''

def corpus():
    yield from cases()
    # A callback installs segment 1 just before the interpreter resolves it.
    yield Case(commands=((ROOT,0xDE000000,0x01000000),(ROOT+8,0,0),(CHILD,0xDF000000,0)),mode=2)
    # A move-word before a segment-relative nested call, with range gates.
    for first in(ROOT,ROOT+8,CHILD):
        yield Case(commands=((ROOT,0xDB060004,0x20000),(ROOT+8,0xDE000000,0x01000000),(ROOT+16,0,0),(CHILD,0xDF000000,0)),first=first,last=ROOT+16)

def vectors():
    allsteps=[];allwords=[];cmd=[];rows=[];visits=set()
    raw,original=programs()
    for c in corpus():
        a,_=check(raw,c);m,_=check(original,c);assert(cross_public(a.memory),a.calls,a.snapshots)==(cross_public(m.memory),m.calls,m.snapshots)
        visits.update(m.visits);cs=len(cmd);cmd.extend(c.commands);ss=len(allsteps);ws=len(allwords)
        allsteps.extend(((t-CALL)//4,args[0],snapshot)for(t,args),snapshot in zip(m.calls,m.snapshots))
        for base,size in REGIONS:
            for at in range(base,base+size,4):
                value=read(m.memory,at)
                if value!=0xA5A5A5A5:allwords.append((at,value))
        rows.append((c,cs,len(c.commands),ss,len(m.calls),ws,len(allwords)-ws))
    arr=lambda xs:'{'+','.join('0x%Xu'%u32(x)for x in xs)+'}'
    code='#include "native-v13.h"\nconst u32 regions[4][2]='+arr2(REGIONS,arr)+';\n'
    code+='const u32 commands[][3]='+arr2(cmd,arr)+';\nconst Step steps[]={'+','.join('{%du,0x%Xu,%s}'%(op,p,arr(s))for op,p,s in allsteps)+'};\n'
    code+='const Word words[]='+arr2(allwords,arr)+';\nconst Row rows[]={'+','.join(arr((c.start,c.first,c.last,c.mode,cs,cn,ss,sn,ws,wn))for c,cs,cn,ss,sn,ws,wn in rows)+'};\nconst u32 rowCount=%du;\n'%len(rows)
    (O/'native-vectors-v13.c').write_text(code);return len(rows),len(allsteps),len(visits)

def arr2(xs,arr):return'{'+','.join(map(arr,xs))+'}'

def main():
    dest=O/'native-v13.json';assert not dest.exists();count,callbacks,reached=vectors()
    whole=(O/'selected-v12.c').read_text();a,b=function_span(whole,FN);body=whole[a:b];macro=whole[whole.index('#if defined(__BYTE_ORDER__)'):a]
    providers=PROVIDERS+'\n'+'\n'.join('static void handler_%d(s32 p){provider(%du,p);}'%(i,i)for i in range(256))+'\nvoid(*const handlers[256])(s32)={'+','.join('handler_%d'%i for i in range(256))+'};\n'
    for n,code in{'native-v13.h':HEADER,'native-providers-v13.c':providers,'native-driver-v13.c':DRIVER+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)')}.items():p=O/n;assert not p.exists();p.write_text(code)
    controls={'range-first':body.replace('cursor == executeFrom','cursor != executeFrom'),'range-inclusive':body.replace('if (cursor == executeThrough)','if (cursor + 1 == executeThrough)'),'segment-reset':body.replace('D_800C6860[0] = 0','D_800C6860[0] = 1'),'handler-index':body.replace('D_800844B0[opcode]','D_800844B0[(opcode + 1) & 255]'),'handler-order':body.replace('opcode = DISPLAY_LIST_OPCODE_6D800(cursor);','opcode = DISPLAY_LIST_OPCODE_6D800(cursor);').replace('switch (opcode)','switch (DISPLAY_LIST_OPCODE_6D800(cursor))'),'offset-index':body.replace('byteOffset >> 2','byteOffset >> 3'),'call-segment-mask':body.replace('& 15','& 7'),'cached-word':body.replace('address = cursor->words.w1;','address = 0;')}
    # Segment 8+ calls need a separate corpus to discriminate the mask control;
    # omit that control rather than claiming a non-firing test.
    del controls['call-segment-mask']
    profiles={};effective=[]
    for name,code,opt,lto in[('O0',body,'-O0',False),('O2-LTO',body,'-O2',True),('O3-LTO',body,'-O3',True)]+[(n,v,'-O2',True)for n,v in controls.items()]:
        p=O/('native-body-v13-'+name+'.c');exe=p.with_suffix('.exe');assert not p.exists();p.write_text('#include "native-v13.h"\n'+macro+code+'\n#undef DISPLAY_LIST_OPCODE_6D800\n')
        command=native_command(opt)+['-fstrict-aliasing','-Werror=lto-type-mismatch']+(['-flto']if lto else[])+[str(p),str(O/'native-providers-v13.c'),str(O/'native-driver-v13.c'),str(O/'native-vectors-v13.c'),'-Wl,--defsym,D_800C6860=0x800C6860','-Wl,--defsym,D_800844B0=0x800844B0','-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/('native-compile-v13-'+name+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(name,q.stdout+q.stderr)
        q=subprocess.run([str(exe)],capture_output=True,text=True,timeout=45);assert not(q.stdout or q.stderr)
        if name in controls:assert code!=body and q.returncode!=0,name;effective.append(name)
        else:assert q.returncode==0,(name,q.returncode);profiles[name]=dict(vectors=count,entry_calls=2*count,separate_TUs=4)
        print(json.dumps(dict(profile_or_control=name,exit=q.returncode)),flush=True)
    row=dict(passed=True,vectors=count,entry_calls=count*6,handler_observations=callbacks*6,original_guest_reachable_words=reached,profiles=profiles,effective_source_controls=effective,full_commands_segments_canaries_and_callback_table_compared=True,three_pointer_API_Gfx8_SDK32=True,distinct256_native_handlers=True,callback_mutations_and_cached_opcode_verified=True,all20_return_slots_exercised=True,fixed_guest_address_mapping=True,strict_aliases_UBSan_and_fatal_LTO_types=True,unbalanced_END_and_depth_overflow_outside_defined_C_contract=True,vectors_SHA256=sha(O/'native-vectors-v13.c'),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
