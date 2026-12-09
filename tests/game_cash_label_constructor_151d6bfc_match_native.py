"""Exact root C plus all five real C providers in separate SDK32 units."""
from tools.experiments.game_cash_label_constructor_151d6bfc_match import *
import tools.tests.game_cash_label_constructor_151d6bfc_match_guest as g
from tools.tests.test_game_projected_packet_draw import native_command

def span(text,name):
    import re
    matches=list(re.finditer(r'^[A-Za-z_]\w*(?:\s*\*+\s*|\s+)'+name+r'\s*\([^;{}]*\)\s*\{',text,re.M));assert len(matches)==1,(name,len(matches))
    start=matches[0].start();opening=text.index('{',start);depth=0
    for token in re.finditer(r'/\*[\s\S]*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|[{}]',text[opening:]):
        if token[0]=='{':depth+=1
        elif token[0]=='}':
            depth-=1
            if not depth:return start,opening+token.end()
    raise AssertionError(name)

EXTRA=r'''
typedef struct {s32 value;u8 padding[24];} StatusWordB21B0;
typedef struct {s8 value;u8 padding[27];} StatusSignedByteB21B0;
typedef struct {u8 value;u8 padding[27];} StatusUnsignedByteB21B0;
extern s16 D_800D2340;
extern StatusWordB21B0 D_800D213C[],D_800D2140[],D_800D2148[];
extern StatusSignedByteB21B0 D_800D2144[],D_800D2145[];
extern StatusUnsignedByteB21B0 D_800D2146[];
extern s32 D_80082FA0;
u8 *func_15167A68(s32,s32,s32,s32,u8,s32);
s32 func_1503F62C(s32,s32,u8**,u8*,u8**,u8**,u8**);
void func_1503F5B8(u8*,s32,s32,f32,f32,s32);
u8 *func_1515D480(s32);
u8 *func_1515D440(void);
struct249 *func_1509B704(s16);
u8 *func_150CFD20(u8*);
u8 *func_150CFD5C(u8*);
s32 func_150CFD84(u8*,u8**);
s32 func_150CFDB8(u8*);
void func_150CFE3C(u8*);
void *func_15149130(s16,s8,s8,s8,u8,u8,u32,u8,s32);
s32 actual_func_15157010(s32,s32,f32,s32,s32,s32,u8,s32);
s32 actual_func_150859AC(s16,s16);
u16 *actual_func_1509B570(s32);
void *actual_func_150CFF10(u8,u8*,s16,s32,s8,u8,u8,s32);
void *actual_memcpy(void*,const void*,size_t);
'''

DRIVER=r'''
#include "common.h"
typedef char ABI[(sizeof(void*)==4&&sizeof(CashModel151D6BFC)==88&&sizeof(CashLabel151D6BFC)==16&&sizeof(CashText151D6BFC)==20&&__builtin_offsetof(CashModel151D6BFC,actor)==60&&__builtin_offsetof(CashModel151D6BFC,position)==68&&__builtin_offsetof(CashText151D6BFC,payload)==4)?1:-1];
struct17 D_800A5480;
u32 D_800AB250;
s16 D_800D2340;
StatusWordB21B0 D_800D213C[1],D_800D2140[1],D_800D2148[1];
StatusSignedByteB21B0 D_800D2144[1],D_800D2145[1];
StatusUnsignedByteB21B0 D_800D2146[1];
s32 D_80082FA0;
ROWS
static const struct Row *row;
static u8 *arena,*actor,*script,*modelNode,*textNode,*child,*buffers;
static u8 identity,*privateText;
static u32 stage,rootCopies,privateLength,modelCalls,textCalls,copyCalls;
static u32 outputs[ROW_COUNT];
static void die(u32 code){__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
static u32 load(const void*p,u32 n){const u8*b=p;u32 i,v=0;for(i=0;i<n;i++)v|=(u32)b[i]<<(8*i);return v;}
static void store(void*p,u32 v,u32 n){u8*b=p;u32 i;for(i=0;i<n;i++)b[i]=(u8)(v>>(8*i));}
static u32 fp(f32 v){union{f32 f;u32 u;}b;b.f=v;return b.u;}
static void stringWord(u32 mutation){u8*b=(u8*)&D_800AB250;b[0]=mutation?54:53;b[1]=mutation?57:48;b[2]=mutation?0:48;b[3]=0;}
static void allocate(void){u32 base,result,wanted;__asm__ volatile("int $0x80":"=a"(base):"0"(45),"b"(0):"memory");wanted=(base+4095u)&~4095u;
 __asm__ volatile("int $0x80":"=a"(result):"0"(45),"b"(wanted+65536):"memory");if(result!=wanted+65536)die(1);arena=(u8*)wanted;
 actor=arena;script=arena+4096;modelNode=arena+8192;textNode=arena+12288;child=arena+16384;buffers=arena+20480;}
__attribute__((noipa)) u8 *func_15167A68(s32 kind,s32 owner,s32 bytes,s32 one,u8 mode,s32 final){
 if(kind!=54||(u32)owner!=row->owner||bytes!=288||one!=1||mode!=(u8)row->channel||final!=1)die(2);
 if(row->mutation&1){actor[59]^=0x55;D_800D2148[0].value=(s32)(row->value+row->seed+17u);stringWord(1);}
 return row->model?modelNode:0;}
__attribute__((noipa)) s32 func_1503F62C(s32 resource,s32 flags,u8**outBuffers,u8*count,u8**first,u8**second,u8**outChild){
 if(resource!=165||flags!=23)die(3);*outBuffers=buffers;*count=3;*first=buffers+16;*second=buffers+32;*outChild=child;return 0;}
__attribute__((noipa)) void guMtxIdentF(f32 mf[4][4]){u32 i,j;for(i=0;i<4;i++)for(j=0;j<4;j++)mf[i][j]=i==j?1.0f:0.0f;}
__attribute__((noipa)) void func_1503F5B8(u8*p,s32 one,s32 selector,f32 scale,f32 zero,s32 last){if(p!=child||one!=1||selector||scale!=1.0f||zero!=0.0f||last)die(4);}
u8 *func_1515D480(s32 n){(void)n;die(5);return 0;}
u8 *func_1515D440(void){die(6);return 0;}
__attribute__((noipa)) struct249 *func_1509B704(s16 id){if(id!=131)die(7);if(row->mutation&2){D_800D2148[0].value=(s32)0xdeadbeefu;actor[59]^=0x33;}return row->found?(struct249*)script:0;}
__attribute__((noipa)) void *func_15149130(s16 duration,s8 a,s8 b,s8 kind,u8 first,u8 second,u32 bytes,u8 view,s32 owner){
 if(duration!=150||a!=-1||b!=-1||kind!=5||first!=3||second!=71||bytes!=58+2*privateLength||view!=(u8)row->channel||(u32)owner!=row->owner)die(8);
 if(row->mutation&4){actor[59]^=0x77;store(&D_800AB250,55,4);}return row->text?textNode:0;}
MODEL_TABLE
__attribute__((noipa)) s32 func_15157010(s32 word,s32 selector,f32 scale,s32 records,s32 value,s32 extra,u8 view,s32 owner){
 u8*p=(u8*)word;u32 i,v;if(stage++!=0||selector||scale!=1.0f||records||value||extra||view!=(u8)row->channel||(u32)owner!=row->owner)die(9);
 for(i=0;i<MODEL_COUNT;i++){v=load(p+modelFields[i][0],modelFields[i][1]);if(modelFields[i][0]==60){if(v!=(u32)actor)die(10);}else if(v!=modelFields[i][2])die(11);}
 if(p[64]!=identity||load(p+68,4)!=fp(D_800A5480.unk0)||load(p+72,4)!=fp(D_800A5480.unk4)||load(p+76,4)!=fp(D_800A5480.unk8))die(12);
 modelCalls++;return actual_func_15157010(word,selector,scale,records,value,extra,view,owner);}
__attribute__((noipa)) s32 func_150859AC(s16 slot,s16 field){if(stage++!=1||slot!=0||field!=6)die(13);return actual_func_150859AC(slot,field);}
__attribute__((noipa)) u16 *func_1509B570(s32 id){if(stage++!=2||id!=131)die(14);return actual_func_1509B570(id);}
__attribute__((noipa)) void *func_150CFF10(u8 tag,u8*text,s16 duration,s32 bytes,s8 kind,u8 flags,u8 view,s32 owner){
 u8*result;u32 i;if(stage++!=3||tag!=99||duration!=150||bytes!=16||kind!=3||flags!=1||view!=(u8)row->channel||(u32)owner!=row->owner)die(15);
 privateText=text;privateLength=row->mutation&1?2:3;
 for(i=0;i<4;i++){u8 want=i==0?(row->mutation&1?54:53):i==1?(row->mutation&1?57:48):i==2?(row->mutation&1?0:48):0;if(text[i]!=want)die(16);}
 textCalls++;result=actual_func_150CFF10(tag,text,duration,bytes,kind,flags,view,owner);
 if(result){TextDescriptorFC5F0*s=(TextDescriptorFC5F0*)(result+40);if(s->source!=text||s->start!=text||s->next!=text+privateLength||s->length!=privateLength)die(17);
 for(i=0;i<=privateLength;i++)if(s->buffers[0][i]!=text[i])die(18);}
 return result;}
__attribute__((noipa)) void *memcpy(void*dst,const void*src,size_t n){
 if(n==16){const CashLabel151D6BFC*p=src;if(stage++!=4||(u8*)src!=privateText+4||dst!=textNode+80||p->actor!=actor||p->identity!=(u8)(identity^(row->mutation&1?0x55:0))||p->amount!=row->expected||p->fadeStart!=8||p->fadeRate!=31)die(19);rootCopies++;}
 copyCalls++;return actual_memcpy(dst,src,n);}
__attribute__((force_align_arg_pointer)) void _start(void){u32 k,i;allocate();for(k=0;k<ROW_COUNT;k++){
 row=&rows[k];for(i=0;i<24576;i++)arena[i]=(u8)(i*29+row->seed*11+90);identity=actor[59];store(script+10,32,2);store(script+132,row->state,4);
 D_800D2148[0].value=(s32)row->value;D_800A5480.unk0=1.25f;D_800A5480.unk4=-2.5f;D_800A5480.unk8=3.75f;stringWord(0);
 stage=0;rootCopies=0;privateText=0;privateLength=0;modelCalls=textCalls=copyCalls=0;
 func_151D6BFC(actor,(u8)row->channel,(s32)row->owner);
 /* Retained text pointers have expired with the root frame. Observe them only
  * inside the factory wrapper above; heap payload and line buffers remain live. */
 privateText=0;
 if(stage!=(row->text?5u:4u)||rootCopies!=row->text||modelCalls!=1||textCalls!=1)die(20);
 if(row->text){CashLabel151D6BFC*p=(CashLabel151D6BFC*)(textNode+80);if(p->actor!=actor||p->identity!=(u8)(identity^(row->mutation&1?0x55:0))||p->amount!=row->expected||p->fadeStart!=8||p->fadeRate!=31)die(21);}
 outputs[k]=row->expected;}
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(outputs),"d"(sizeof(outputs)):"memory");die(0);}
'''

def main():
    dest=O/'native-v21.json';folder=O/'native-v21';assert not dest.exists()and not folder.exists();folder.mkdir()
    text=(O/'candidate-v18.c').read_text();a,b=span(text,FN);start=text.index('typedef struct {\n    u8 flags;')
    header='#include <ultra64.h>\n#include "structs.h"\n#include <string.h>\n'+text[start:a]+EXTRA
    textsource=(B/'conker/src/game/generated_FC5F0.c').read_text();begin=textsource.index('typedef struct {\n    u8 tag;');end=textsource.index('} TextDescriptorFC5F0;',begin)+len('} TextDescriptorFC5F0;')
    header+=textsource[begin:end]+'\n'
    begin=textsource.index('typedef struct {\n    u8 pad0[0x14];');end=textsource.index('} BufferState;',begin)+len('} BufferState;')
    header+=textsource[begin:end]+'\nvoid '+FN+'(u8*,u8,s32);\n'
    (folder/'common.h').write_text(header);(folder/'root.c').write_text('#include "common.h"\n'+text[a:b]+'\n')
    providers=[]
    primary=(('func_15157010','conker/src/game/generated_183640.c'),('func_150859AC','conker/src/game/generated_B21B0.c'),('func_1509B570','conker/src/game_C8950.c'),('func_150CFF10','conker/src/game/generated_FC5F0.c'),('memcpy','conker/src/libultra/libc/string.c'))
    for name,path in primary:
        source=(B/path).read_text();a,b=span(source,name);body=source[a:b];renamed=body.replace(name+'(', 'actual_'+name+'(',1)
        assert renamed!=body
        providers.append(renamed)
    for name in ('func_150CFD20','func_150CFD5C','func_150CFD84','func_150CFDB8','func_150CFE3C'):
        a,b=span(textsource,name);providers.append(textsource[a:b])
    (folder/'providers.c').write_text('#include "common.h"\n'+'\n\n'.join(providers)+'\n')
    cases=list(g.corpus());rows=[]
    for c in cases:rows.append('{'+','.join(hex(g.U(v))+'u'for v in(c.value,c.state,c.found,c.model,c.text,c.mutation,c.seed,c.channel,c.owner,g.amount(c)))+'}')
    rowtext='struct Row{u32 value,state,found,model,text,mutation,seed,channel,owner,expected;};\nstatic const struct Row rows[]={'+',\n'.join(rows)+'};\n#define ROW_COUNT '+str(len(rows))+'\n'
    table='static const u32 modelFields[][3]={'+','.join('{'+','.join(map(str,row))+'}'for row in g.MODEL_FIELDS)+'};\n#define MODEL_COUNT '+str(len(g.MODEL_FIELDS))+'\n'
    (folder/'driver.c').write_text(DRIVER.replace('ROWS',rowtext).replace('MODEL_TABLE',table));runs=[]
    for opt in ('-O0','-O2','-O3'):
        objects=[]
        for name in ('root','providers','driver'):
            obj=folder/(name+opt+'.o');extra=['-Wno-return-type','-Wno-int-conversion','-Wno-incompatible-pointer-types']if name=='providers'else[]
            command=native_command(opt)+['-flto','-fstrict-aliasing',*extra,'-c',str(folder/(name+'.c')),'-o',str(obj)]
            q=subprocess.run(command,cwd=R,capture_output=True);(folder/(name+opt+'-compile.log')).write_bytes(q.stdout+q.stderr);assert q.returncode==0,q.stderr.decode();objects.append(obj)
        exe=folder/('native'+opt[1:]);command=native_command(opt)+['-flto','-fstrict-aliasing',*[str(p)for p in objects],'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True);(folder/(opt[1:]+'-link.log')).write_bytes(q.stdout+q.stderr);assert q.returncode==0,q.stderr.decode()
        run=subprocess.run([str(exe)],cwd=R,capture_output=True);(folder/(opt[1:]+'-output.bin')).write_bytes(run.stdout)
        assert run.returncode==0 and run.stderr==b'',(opt,run.returncode,run.stderr)
        assert list(struct.unpack('<'+str(len(cases))+'I',run.stdout))==[g.amount(c)for c in cases]
        runs.append(dict(profile=opt,cases=len(cases),exit=0,executable_SHA256=sha(exe)))
    result=dict(passed=True,cases_per_profile=len(cases),executions=3*len(cases),profiles=runs,
                exact_final_root_C_and_all5_actual_provider_bodies=True,provider_definition_names_only_renamed_for_typed_observation_wrappers=True,
                additional5_actual_string_helper_C_bodies=True,root_providers_caller_in_separate_translation_units=True,
                SDK32_LTO_strict_aliasing_trapping_UBSan=True,record_sizes=[88,16,20],
                untyped_brk_arena_for_allocated_provider_objects=True,defined_fields_only_no_padding_comparison=True,
                retained_text_pointers_observed_only_while_root_frame_live=True,
                legacy_provider_only_diagnostics_disabled=['return-type','int-conversion','incompatible-pointer-types'],
                source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
