"""Typed native32 construction with every record byte, table slot and ABI lane checked."""
import json,struct
from tools.experiments import game_eight_slot_effect_150e3020_match as p
from tools.tests import game_eight_slot_effect_150e3020_reference as ref
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command

BASE='''#include <ultra64.h>
typedef struct {u8 type;u8 pad1[15];f32 x,y,z;} Generated1104D0Actor;
extern Generated1104D0Actor *D_800D99D0[8];
'''+p.DECLS+'''
s32 func_150E3020(s32,s32,s32,s32,s32,s32,s32,f32,s32,f32,f32,f32,s32,s16) __attribute__((noinline,noclone));
'''
HARNESS=r'''
struct Case {u32 seed,mask,outcome,mode,coefficient,afterCoefficient;u32 args[14];u8 before[128],after[128],table[8];};
static const struct Case cases[]={CASES};
static struct {u32 pre[4];SlotEffect150E3020 effect;u32 post[4];} input;
static Generated1104D0Actor others[8];Generated1104D0Actor *D_800D99D0[8];
static const struct Case *current;static u32 calls;f32 D_800A1030;
static void quit(u32 n){__asm__ volatile("int $0x80"::"a"(1),"b"(n):"memory");__builtin_unreachable();}
static f32 real(u32 u){union{u32 u;f32 f;}v;v.u=u;return v.f;}
static u32 word(f32 f){union{u32 u;f32 f;}v;v.f=f;return v.u;}
__attribute__((noinline)) void *func_15167A68(s32 kind,s32 context,s32 bytes,s32 flags,u8 channel,u8 mode){u32 i;
 if(calls++||kind!=39||context||bytes!=128||flags!=1||channel!=255||mode!=1)quit(2);
 if(current->mode==1){for(i=0;i<8;i++)D_800D99D0[i]=((current->mask^0xa5u)>>i&1)?&others[i]:0;D_800A1030=real(word(D_800A1030)^0x00800000u);}
 if(current->mode==2){for(i=0;i<8;i++)D_800D99D0[i]=i==(current->seed&7)?0:&others[i];D_800A1030=real(current->seed&1?0x80000000u:0x7fc12345u);}
 if(current->outcome){input.effect.header.type=39;input.effect.header.pad1[0]=0;input.effect.header.pad1[11]=255;input.effect.reserved58[0]=0xa5;input.effect.reserved58[1]=0xc3;input.effect.reserved58[2]=0;input.effect.reserved58[3]=(u8)current->seed;return &input.effect;}
 return 0;
}
static void check(const struct Case*c,u32 indirect){u32 i; s32 answer;
 s32(*volatile callback)(s32,s32,s32,s32,s32,s32,s32,f32,s32,f32,f32,f32,s32,s16)=func_150E3020;
 current=c;calls=0;for(i=0;i<sizeof(input);i++)((u8*)&input)[i]=0xa5;
 for(i=0;i<128;i++)((u8*)&input.effect)[i]=c->before[i];
 for(i=0;i<8;i++)D_800D99D0[i]=(c->mask>>i&1)?&others[i]:0;
 D_800A1030=real(c->coefficient);
 if(indirect)answer=callback((s32)c->args[0],(s32)c->args[1],(s32)c->args[2],(s32)c->args[3],(s32)c->args[4],(s32)c->args[5],(s32)c->args[6],real(c->args[7]),(s32)c->args[8],real(c->args[9]),real(c->args[10]),real(c->args[11]),(s32)c->args[12],(s16)c->args[13]);
 else answer=func_150E3020((s32)c->args[0],(s32)c->args[1],(s32)c->args[2],(s32)c->args[3],(s32)c->args[4],(s32)c->args[5],(s32)c->args[6],real(c->args[7]),(s32)c->args[8],real(c->args[9]),real(c->args[10]),real(c->args[11]),(s32)c->args[12],(s16)c->args[13]);
 if(calls!=1||(u32)answer!=(c->outcome?(u32)&input.effect:0)||word(D_800A1030)!=c->afterCoefficient)quit(3);
 for(i=0;i<128;i++)if(((u8*)&input.effect)[i]!=c->after[i])quit(4);
 for(i=0;i<8;i++){Generated1104D0Actor*expected=c->table[i]==0?0:c->table[i]==1?&input.effect.header:&others[i];if(D_800D99D0[i]!=expected)quit(5);}
 for(i=0;i<4;i++)if(input.pre[i]!=0xa5a5a5a5u||input.post[i]!=0xa5a5a5a5u)quit(6);
}
__attribute__((force_align_arg_pointer)) void _start(void){u32 i,j,count=0;
 if(sizeof(void*)!=4||sizeof(SlotEffect150E3020)!=128||sizeof(Generated1104D0Actor)!=28||(u32)&((SlotEffect150E3020*)0)->target!=28||(u32)&((SlotEffect150E3020*)0)->step!=52||(u32)&((SlotEffect150E3020*)0)->slot!=72||(u32)&((SlotEffect150E3020*)0)->selector!=124)quit(7);
 for(j=0;j<2;j++)for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){check(&cases[i],j);count++;}
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(&count),"d"(4):"memory");quit(0);
}
'''
literal=lambda values:'{'+','.join('0x%Xu'%ref.U(v)for v in values)+'}'

def backing(m):
    raw=bytearray(m[ref.EFFECT+i]for i in range(128))
    for offset in(*range(0x10,0x48,4),0x4C,0x50,0x54,0x6C,0x74,0x78):raw[offset:offset+4]=struct.pack('<I',ref.read(m,ref.EFFECT+offset))
    for offset in(0x4A,0x7C):raw[offset:offset+2]=struct.pack('<H',ref.read(m,ref.EFFECT+offset,2))
    return raw

def program():
    corpus=list(ref.cases());rows=[]
    for c in corpus:
        initial=ref.fixture(c);after,calls,value=ref.reference(initial,c);table=[]
        for i in range(8):
            ptr=ref.read(after,ref.TABLE+4*i);assert ptr in(0,ref.EFFECT,ref.OTHER+i*0x100)
            table.append(0 if ptr==0 else 1 if ptr==ref.EFFECT else 2)
        values=[str(c.seed),str(c.mask),str(c.outcome),str(c.mutation),hex(ref.read(initial,ref.COEFFICIENT))+'u',hex(ref.read(after,ref.COEFFICIENT))+'u',literal(ref.arguments(c)),literal(backing(initial)),literal(backing(after)),literal(table)]
        rows.append('{'+','.join(values)+'}')
    return HARNESS.replace('CASES',',\n'.join(rows)),2*len(corpus)

def main():
    source=(p.O/'selected-source.c').read_text();a,b=function_span(source,p.FN);body=source[a:b];driver,expected=program()
    controls={
        'allocation-kind':body.replace('func_15167A68(0x27,','func_15167A68(0x28,'),
        'slot-limit':body.replace('i < 8','i < 7'),
        'slot-byte':body.replace('effect->slot = i;','effect->slot = i + 1;'),
        'full-table-fallback':body.replace('effect->slot = 0;','effect->slot = 7;'),
        'coordinate-sign':body.replace('(f32)x;','(f32)(u32)x;'),
        'selector':body.replace('effect->selector = selector;','effect->selector = selector + 1;'),
        'reserved-tail':body.replace('effect->timer = 0;','effect->timer = 0;\n    effect->reserved7E[0] = 0;'),
        'early-coefficient':body.replace('SlotEffect150E3020 *effect;','SlotEffect150E3020 *effect;\n    f32 coefficient = D_800A1030;').replace('effect->field54 = D_800A1030;','effect->field54 = coefficient;')}
    assert all(v!=body for v in controls.values());runs=[]
    for label,content,opt,valid in[(f'positive-{v[1:]}',body,v,True)for v in('-O0','-O2','-O3')]+[('positive-lto',body,'-O2',True)]+[(name,content,'-O2',False)for name,content in controls.items()]:
        target,main,exe=[p.O/('native-'+label+suffix)for suffix in('-target.c','-driver.c','.elf')];assert not exe.exists();target.write_text(BASE+content);main.write_text(BASE+driver)
        cmd=native_command(opt)+(['-flto']if label=='positive-lto'else[])
        q=p.subprocess.run(cmd+[str(target.relative_to(p.R)),str(main.relative_to(p.R)),'-o',str(exe.relative_to(p.R))],cwd=p.R,capture_output=True,text=True);(p.O/('native-'+label+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,(label,q.stderr[-2000:])
        q=p.subprocess.run([str(exe)],capture_output=True)
        if valid:assert q.returncode==0 and len(q.stdout)==4 and struct.unpack('<I',q.stdout)[0]==expected,(label,q.returncode,q.stdout)
        else:assert q.returncode in range(1,8)and not q.stdout,(label,q.returncode,q.stdout)
        runs.append(dict(label=label,exit=q.returncode,executions=expected if valid else 0));print(json.dumps(runs[-1]),flush=True)
    report=dict(function=p.FN,separate_target_and_driver_TUs=True,typed_backed_record_header_table_and_callback=True,all14_ABI_words_and_signed_selector=True,complete_record_bytes_and_table_entries_checked=True,all_eight_slots_full_table_allocation_failure=True,post_allocation_coefficient_and_table_mutations=True,direct_and_volatile_callback_calls=True,positive_profiles=4,executions_per_profile=expected,native_executions=4*expected,UBSan_trapping=True,effective_negative_controls=8,guest_stack_aliases_excluded=True,allocation_provider_contract_stub_only=True,runs=runs,source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)

if __name__=='__main__':main()
