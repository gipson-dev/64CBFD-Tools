"""Execute the recovered typed workspace under the real 32-bit SDK ABI."""
import hashlib,json,struct,subprocess
from tools.experiments import game_paired_oscillation_emitter_1515ab88_compile as r
from tools.experiments import game_paired_oscillation_emitter_1515ab88_packet as target_packet
from tools.tests import game_paired_oscillation_emitter_1515ab88_guest as g
DECL='typedef struct {\n    f32 accumulator;\n    OscillationVector15159890 position;\n    f32 heightLimit, baseRate, randomRate;\n    f32 centerBase, centerRange, scalarBase, scalarRange;\n    f32 maximumHeight, heightScale;\n    u8 minimumChannel, channelRange, color[3];\n} PairedEmitter1515AB88;\n\ntypedef struct {\n    u32 flags, secondaryFlags;\n    u16 kind, randomSize;\n    u32 zero0C, zero10;\n    u8 channel[8];\n    u8 alpha, style;\n    s16 duration, count, control22;\n    f32 intensity, scale0, scale1;\n    OscillationVector15159890 position, zeroVector, velocity;\n    f32 scalar;\n    u32 options, retained5C;\n    u8 variant0, variant1, variant2;\n    s8 variant3, variant4;\n    u8 variant5, retained66[10];\n} PairedEmitterRequest1515AB88;\n\nextern f32 D_800A6414, D_800A6418, D_800A641C;\nvoid *func_15130280(void *, u8, void *, s32, u8, s32);\n\n'
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
FIELDS=[(0,4),(4,4),(8,2),(10,2),(12,4),(16,4),*[(i,2)for i in(30,32,34)],*[(i,4)for i in range(36,92,4)]]
PAYLOAD=[(i,4)for i in(0,8,12,16,20,28,32,36)]
def native(blob,fields):
    out=bytearray(blob)
    for off,n in fields:out[off:off+n]=out[off:off+n][::-1]
    return out
def selected_text():
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();types=[]
    for name in('OscillationVector15159890','OscillationPayload151596BC'):
        b=text.index('} '+name+';')+len('} '+name+';');a=text.rfind('typedef struct',0,b);types.append(text[a:b])
    body=text[text.index('/* Drain the accumulated'):]
    return '\n'.join(types)+'\n'+DECL+body
RUNTIME=r'''
typedef struct{u32 seed,failures,count,time;u8 before[128],after[128],descriptor[7][112],payload[7][40];} Row;
extern const Row rows[ROW_COUNT];
typedef struct{struct260 header;u32 gap;PairedEmitter1515AB88 emitter;u8 tail[28];} NativeState;
typedef char ABI[(sizeof(Row)==1336&&sizeof(NativeState)==128&&sizeof(void*)==4&&sizeof(PairedEmitter1515AB88)==60&&sizeof(PairedEmitterRequest1515AB88)==112&&sizeof(OscillationPayload151596BC)==40&&__builtin_offsetof(NativeState,emitter)==40&&__builtin_offsetof(PairedEmitterRequest1515AB88,retained66)==102)?1:-1];
static NativeState state;static union{u32 align;u8 bytes[256];} outputs[7];
static const Row*current;static u32 ni,nf,nfactory,ncopy,error;f32 D_800BE9A4;
static const u32 iv[]={0,1,0xffffffffu,0x80000000u,50,51,4,5,0x7fffffffu};
static const f32 fv[]={0.0f,.125f,.5f,.875f,1.0f,.25f,.75f};
static void bytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 word(f32 v){u32 out;bytes(&out,&v,4);return out;}
static f32 real(u32 v){f32 out;bytes(&out,&v,4);return out;}
s32 func_150ADA20(void){u32 v=iv[(ni+current->seed)%9];ni++;return(s32)v;}
f32 func_150ADA68(void){f32 v=fv[(nf+current->seed)%7];nf++;return v;}
void*func_15130280(void*request,u8 type,void*optional,s32 size,u8 identity,s32 extra){u32 i,j=nfactory++;const u8*p=request;
if(type!=2||optional||size!=40||identity!=((u8*)&state)[12]||extra!=((u8*)&state)[1]||j>=current->count||j>=7){error=1;return 0;}
for(i=0;i<112;i++)if((i<92||(i>=96&&i<102))&&p[i]!=current->descriptor[j][i])error=2;
if(current->failures>>j&1)return 0;bytes(outputs[j].bytes+16,request,112);outputs[j].bytes[0x9c]=0;return outputs[j].bytes;}
void*memcpy(void*d,const void*s,u32 n){u32 i,j=nfactory-1;const u8*p=s;ncopy++;if(j>=7||d!=outputs[j].bytes+0xa8||n!=40){error=3;return d;}for(i=0;i<n;i++)if(p[i]!=current->payload[j][i])error=4;bytes(d,s,n);return d;}
static int run(void){u32 n,i,j,successful;
for(n=0;n<ROW_COUNT;n++){current=rows+n;bytes(&state,current->before,128);D_800BE9A4=real(current->time);ni=nf=nfactory=ncopy=error=0;for(j=0;j<7;j++)for(i=0;i<256;i++)outputs[j].bytes[i]=0xa5;
func_1515AB88(&state.header);successful=0;for(j=0;j<current->count;j++)if(!(current->failures>>j&1))successful++;
if(error||ni!=current->count*7||nf!=1+current->count*6||nfactory!=current->count||ncopy!=successful)return 10;
for(i=0;i<128;i++)if(((u8*)&state)[i]!=current->after[i])return 11;
if(word(D_800BE9A4)!=current->time)return 12;
for(j=0;j<7;j++){u32 made=j<current->count&&!(current->failures>>j&1);for(i=0;i<256;i++){if(made&&i>=16&&i<128){u32 off=i-16;if((off<92||(off>=96&&off<102))&&outputs[j].bytes[i]!=current->descriptor[j][off])return 13;}else if(made&&i==0x9c){if(outputs[j].bytes[i])return 14;}else if(made&&i>=0xa8&&i<0xd0){if(outputs[j].bytes[i]!=current->payload[j][i-0xa8])return 15;}else if(outputs[j].bytes[i]!=0xa5)return 16;}}
}return 0;}
'''
def main():
    target_packet.prepare()
    cases=list(g.corpus())+[g.Case(accumulator=v,time=0.)for v in(0.,1.,2.)];blob=bytearray()
    for c in cases:
        initial=g.fixture(c);wanted,calls,packets,payloads,count=g.reference(initial,c);g.compare(c,[('original',g.truth())])
        blob+=struct.pack('<4I',c.seed,c.failures,count,g.bits(c.time));state_fields=[(i,4)for i in range(40,92,4)]
        blob+=native(g.data(initial,g.STATE,128),state_fields);blob+=native(g.data(wanted,g.STATE,128),state_fields)
        for i in range(7):blob+=native(packets[i],FIELDS)if i<count else bytes(112)
        success=iter(payloads)
        for i in range(7):blob+=native(next(success),PAYLOAD)if i<count and not c.failures>>i&1 else bytes(40)
    assert len(blob)==1336*len(cases)
    fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob);asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
    selected=selected_text();variants=[('selected',selected)]
    for name,old,new in(('threshold','emitter->accumulator > 1.0f','emitter->accumulator >= 1.0f'),('signed-remainder','(u32)func_150ADA20() % 5U','func_150ADA20() % 5'),('channel-range','emitter->channelRange + 1U','emitter->channelRange + 2U'),('parent-id','((u8 *)record)[0xC]','((u8 *)record)[0xD]'),('drain','emitter->accumulator -= 1.0f','emitter->accumulator -= 0.5f'),('payload-size','sizeof(workspace.payload)','sizeof(workspace.payload)-4')):
        assert old in selected,(name,old);variants.append((name,selected.replace(old,new)))
    results=[];header='#include <ultra64.h>\n#include "structs.h"\nextern f32 D_800BE9A4;\nf32 func_150ADA68(void);s32 func_150ADA20(void);void*memcpy(void*,const void*,u32);\n'
    for name,body in variants:
        for opt in(('-O0','-O2','-O3')if name=='selected'else('-O2',)):
            source=r.O/('replay-native-'+name+opt+'.c');exe=source.with_suffix('');source.write_text(header+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
            q=subprocess.run(native_command(opt,True)+['-fstrict-aliasing','-fno-inline','-Wno-unused-function',str(source),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True);(r.O/(source.stem+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            q=subprocess.run([str(exe)],cwd=r.R,capture_output=True,timeout=30);assert not q.stderr
            assert(q.returncode==0)==(name=='selected'),(name,opt,q.returncode)
            results.append(dict(variant=name,optimization=opt,exit=q.returncode))
    report=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,SDK32_UBSan_strict_aliasing_no_inline=True,
      all_initialized98_request_and40_payload_bytes_checked=True,uninitialized14_request_bytes_guest_only=True,
      complete128_state_bytes_and_output_sentinels_checked=True,all_rows_original_ISA_checked=True,
      effective_C_controls=len(variants)-1,fixture_SHA256=hashlib.sha256(blob).hexdigest(),results=results,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
