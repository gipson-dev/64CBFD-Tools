"""SDK32 emitter contract with explicitly scripted geometry/trig providers."""
import hashlib,json,math,struct,subprocess
from tools.experiments import game_radial_oscillation_emitter_15159c08_compile as r
from tools.experiments import game_radial_oscillation_emitter_15159c08_packet as target_packet
from tools.tests import game_radial_oscillation_emitter_15159c08_guest as g
DECL='#include "structs.h"\n\ntypedef struct {\n    struct17 position;\n    struct17 direction;\n    f32 lifetime, radius;\n    f32 angleX, angleY;\n    f32 accumulator, baseRate, randomRate;\n} RadialEmitter15159C08;\n\ntypedef struct {\n    u32 flags, zero04;\n    u16 kind, randomSize;\n    u32 zero0C, zero10;\n    u8 channel[8];\n    u8 alpha, style;\n    s16 duration, count, zero22;\n    f32 zero24, scale0, scale1;\n    struct17 position, zeroVector, velocity;\n    f32 scalar;\n    u32 options, untouched5C;\n    u8 variant0, variant1, variant2;\n    s8 variant3;\n    u8 untouched64[12];\n} RadialRequest15159C08;\n\nextern u8 D_800BE9EB;\ns32 func_151454BC(u8, f32, struct17 *);\nf32 cosf(f32);\nvoid func_150A7960(f32 [4][4], f32, f32, f32, f32 *, f32 *, f32 *);\n\n'
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
FIELDS=[(0,4),(4,4),(8,2),(10,2),(12,4),(16,4),*[(i,2)for i in(30,32,34)],*[(i,4)for i in range(36,92,4)]]
PAYLOAD=[(i,4)for i in(0,8,12,16,20,24,28,32)]
def native(blob,fields):
    out=bytearray(blob)
    for off,n in fields:out[off:off+n]=out[off:off+n][::-1]
    return out
def selected_text():
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();b=text.index('} MotionPayload1515A11C;')+len('} MotionPayload1515A11C;');a=text.rfind('typedef struct',0,b);payload=text[a:b]
    a=text.index('/* Emit randomized');b=text.index('\n/* Advance two byte oscillators',a)
    return payload+'\n'+DECL+text[a:b]
RUNTIME=r'''
typedef struct {u32 seed,gate,failures,count,time;u8 before[128],after[128];u8 descriptor[7][112],payload[7][36];u32 trigCount,trigArgs[14],trigResult[14],trigKind[14];} Row;
extern const Row rows[ROW_COUNT];
typedef struct {struct260 header;u32 gap;RadialEmitter15159C08 emitter;u8 tail[36];} NativeState;
typedef char ABI[(sizeof(Row)==1484&&sizeof(NativeState)==128&&sizeof(void*)==4&&sizeof(RadialRequest15159C08)==112&&sizeof(MotionPayload1515A11C)==36&&__builtin_offsetof(NativeState,emitter)==40)?1:-1];
static NativeState state;static union{u32 align;u8 bytes[256];} outputs[7];
static const Row*current;static u32 ni,nf,nt,nmatrix,npoint,nfactory,ncopy,error;u8 D_800BE9EB;f32 D_800BE9A4;
static const u32 iv[]={0,1,0xffffffffu,0x80000000u,50,51,4,5,0x7fffffffu};
static const f32 fv[]={0.0f,.125f,.5f,.875f,1.0f,.25f,.75f};
static void bytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 word(f32 v){u32 out;bytes(&out,&v,4);return out;}
static f32 real(u32 v){f32 out;bytes(&out,&v,4);return out;}
s32 func_151454BC(u8 view,f32 distance,struct17*position){if(view!=(u8)current->seed||word(distance)!=0x453b8000u||position!=&state.emitter.position)error=1;return current->gate;}
s32 func_150ADA20(void){u32 v=iv[(ni+current->seed)%9];ni++;return(s32)v;}
f32 func_150ADA68(void){f32 v=fv[(nf+current->seed)%7];nf++;return v;}
static f32 trig(f32 arg,u32 kind){u32 i=nt++;if(i>=current->trigCount){error=2;return 0.0f;}if(word(arg)!=current->trigArgs[i]||kind!=current->trigKind[i])error=3;return real(current->trigResult[i]);}
f32 sinf(f32 x){return trig(x,0);}f32 cosf(f32 x){return trig(x,1);}
void func_150A8050(f32 matrix[4][4],f32 ax,f32 ay,f32 az){f32 shared=ax+2.0f*ay;u32 i;nmatrix++;if(word(az)!=0)error=4;for(i=0;i<16;i++)((f32*)matrix)[i]=(i+1)*.0625f+shared;}
void func_150A7960(f32 matrix[4][4],f32 x,f32 y,f32 z,f32*ox,f32*oy,f32*oz){npoint++;*ox=x+matrix[0][0];*oy=y+matrix[0][1];*oz=z+matrix[0][2];}
void*func_151303BC(void*request,u8 type,s32 size){u32 i,j=nfactory++;const u8*p=request;if(type!=2||size!=36||j>=current->count||j>=7){error=5;return 0;}for(i=0;i<112;i++)if((i<92||(i>=96&&i<100))&&p[i]!=current->descriptor[j][i])error=6;if(current->failures>>j&1)return 0;bytes(outputs[j].bytes+16,request,112);outputs[j].bytes[0x9c]=0;return outputs[j].bytes;}
void*memcpy(void*d,const void*s,u32 n){u32 i,j=nfactory-1;const u8*p=s;ncopy++;if(j>=7||d!=outputs[j].bytes+0xa8||n!=36){error=7;return d;}for(i=0;i<n;i++)if(p[i]!=current->payload[j][i])error=8;bytes(d,s,n);return d;}
static int run(void){u32 n,i,j,successful;
for(n=0;n<ROW_COUNT;n++){current=rows+n;bytes(&state,current->before,128);D_800BE9EB=(u8)current->seed;D_800BE9A4=real(current->time);ni=nf=nt=nmatrix=npoint=nfactory=ncopy=error=0;for(j=0;j<7;j++)for(i=0;i<256;i++)outputs[j].bytes[i]=0xa5;
func_15159C08(&state.header);
successful=0;for(j=0;j<current->count;j++)if(!(current->failures>>j&1))successful++;
if(error||ni!=current->count*5||nf!=(current->gate?1+current->count*9:0)||nt!=current->trigCount||nmatrix!=current->count||npoint!=current->count||nfactory!=current->count||ncopy!=successful)return 10;
for(i=0;i<128;i++)if(((u8*)&state)[i]!=current->after[i])return 11;
if(D_800BE9EB!=(u8)current->seed||word(D_800BE9A4)!=current->time)return 12;
for(j=0;j<7;j++){u32 made=j<current->count&&!(current->failures>>j&1);for(i=0;i<256;i++){if(made&&i>=16&&i<128){u32 off=i-16;if((off<92||(off>=96&&off<100))&&outputs[j].bytes[i]!=current->descriptor[j][off])return 13;}else if(made&&i==0x9c){if(outputs[j].bytes[i])return 14;}else if(made&&i>=0xa8&&i<0xcc){if(outputs[j].bytes[i]!=current->payload[j][i-0xa8])return 15;}else if(outputs[j].bytes[i]!=0xa5)return 16;}}
}return 0;}
'''
def main():
    target_packet.prepare()
    cases=list(g.corpus())+[g.Case(accumulator=v,time=0.)for v in(0.,1.,2.)];blob=bytearray()
    for c in cases:
        initial=g.fixture(c);wanted,calls,packets,payloads,count=g.reference(initial,c);g.compare(c,[('original',g.truth())])
        blob+=struct.pack('<5I',c.seed,c.gate,c.failures,count,g.bits(c.time));state_fields=[(i,4)for i in range(0x28,0x5C,4)]
        blob+=native(g.data(initial,g.STATE,128),state_fields);blob+=native(g.data(wanted,g.STATE,128),state_fields)
        for i in range(7):blob+=native(packets[i],FIELDS)if i<count else bytes(112)
        success=iter(payloads)
        for i in range(7):blob+=native(next(success),PAYLOAD)if i<count and not c.failures>>i&1 else bytes(36)
        trig=[(0 if t==g.SIN else 1,a[0],g.bits((math.sin if t==g.SIN else math.cos)(g.floating(a[0]))))for t,a in calls if t in(g.SIN,g.COS)]
        blob+=struct.pack('<I',len(trig))
        for part in(1,2,0):blob+=struct.pack('<14I',*([x[part]for x in trig]+[0]*(14-len(trig))))
    assert len(blob)==1484*len(cases)
    fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob);asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
    selected=selected_text();variants=[('selected',selected)]
    for name,old,new in(('threshold','emitter->accumulator > 1.0f','emitter->accumulator >= 1.0f'),('option-reset','request.options &= ~0xC0U','request.options &= ~0U'),('center','* 100.0f + 240.0f','* 100.0f + 239.0f'),('signed-channel','(u32)func_150ADA20() % 51U','func_150ADA20() % 51'),('drain','emitter->accumulator -= 1.0f','emitter->accumulator -= 0.5f'),('payload-size','sizeof(payload)','sizeof(payload)-4')):
        assert old in selected,(name,old);variants.append((name,selected.replace(old,new)))
    results=[]
    header='#include <ultra64.h>\n#include "structs.h"\nextern f32 D_800BE9A4;\nf32 sinf(f32);f32 func_150ADA68(void);s32 func_150ADA20(void);\nvoid *func_151303BC(void *,u8,s32);void*memcpy(void*,const void*,u32);\nvoid func_150A8050(f32[4][4],f32,f32,f32);\n'
    for name,body in variants:
        for opt in(('-O0','-O2','-O3')if name=='selected'else('-O2',)):
            source=r.O/('replay-native-'+name+opt+'.c');exe=source.with_suffix('');source.write_text(header+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
            q=subprocess.run(native_command(opt,True)+['-fstrict-aliasing','-fno-inline','-Wno-unused-function',str(source),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True);(r.O/(source.stem+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            q=subprocess.run([str(exe)],cwd=r.R,capture_output=True,timeout=30);assert not q.stderr
            assert(q.returncode==0)==(name=='selected'),(name,opt,q.returncode)
            results.append(dict(variant=name,optimization=opt,exit=q.returncode))
    report=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,SDK32_UBSan_strict_aliasing_no_inline=True,
        all_initialized96_request_and36_payload_bytes_checked=True,uninitialized16_request_bytes_guest_only=True,
        complete128_state_bytes_and_output_sentinels_checked=True,all_rows_original_ISA_checked=True,
        bounded_geometry_and_trig_contract_only=True,real_geometry_or_trig_implementation_not_claimed=True,
        effective_C_controls=len(variants)-1,fixture_SHA256=hashlib.sha256(blob).hexdigest(),results=results,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
