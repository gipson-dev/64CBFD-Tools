"""SDK32 source/ABI check; native padding is unspecified, guest checks every byte."""
import hashlib,json,struct,subprocess
from tools.experiments import game_paired_oscillation_constructor_15159890_compile as r
from tools.experiments import game_paired_oscillation_constructor_15159890_packet as target_packet
from tools.tests import game_paired_oscillation_constructor_15159890_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

DESC_FIELDS=[(0,4),(4,4),(8,2),(10,2),(12,4),(16,4),*[(i,2)for i in(30,32,34)],*[(i,4)for i in range(36,92,4)]]
PAYLOAD_FIELDS=[(i,4)for i in(0,8,12,16,20,28,32,36)]
INITIALIZED=set(range(92))|set(range(96,100))
def native(blob,fields):
    out=bytearray(blob)
    for at,n in fields:out[at:at+n]=out[at:at+n][::-1]
    return out
def extract():
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text()
    b=text.index('} OscillationPayload151596BC;')+len('} OscillationPayload151596BC;');a=text.rfind('typedef struct',0,b)
    end=text.index('\ns32 func_15159C08');start=text.index('typedef struct {\n    f32 x, y, z;\n} OscillationVector15159890;')
    return text[a:b]+'\n'+text[start:end]
RUNTIME=r'''
typedef struct {u32 seed,success,mutation,wrapped;OscillationVector15159890 position,velocity;u8 descriptor[112],payload[40];} Row;
extern const Row rows[ROW_COUNT];
typedef char ABI[(sizeof(void*)==4&&sizeof(Row)==192&&sizeof(OscillationRequest15159890)==112&&sizeof(OscillationPayload151596BC)==40&&__builtin_offsetof(OscillationRequest15159890,position)==48&&__builtin_offsetof(OscillationRequest15159890,velocity)==72&&__builtin_offsetof(OscillationRequest15159890,untouched5C)==92&&__builtin_offsetof(OscillationRequest15159890,untouched64)==100)?1:-1];
static const u32 iv[]={0,1,0xffffffffu,0x80000000u,24,25,100,101,4,5,0x7fffffffu};
static const f32 fv[]={0.0f,0.25f,0.5f,0.75f,1.0f,-0.0f,-0.125f,1.125f};
static const u32 cb[]={0x3e19999a,0x3e19999a,0x3dcccccd,0x3da3d70a,0x3dcccccd,0x3da3d70a,0x3a83126f};
f32 D_800A63A8,D_800A63AC,D_800A63B0,D_800A63B4,D_800A63B8,D_800A63BC,D_800A63C0;
static f32*const constants[]={&D_800A63A8,&D_800A63AC,&D_800A63B0,&D_800A63B4,&D_800A63B8,&D_800A63BC,&D_800A63C0};
static OscillationVector15159890 position,velocity;static union{u32 align;u8 bytes[256];} output;
static u8 descriptor[112];static const Row*current;static u32 ni,nf,ordinal,nfactory,ncopy,error;
static void bytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static void effect(void){u32 i;if((current->mutation&1)&&!ordinal){for(i=0;i<12;i++){((u8*)&position)[i]^=(u8)(i*7+0x5b);((u8*)&velocity)[i]^=(u8)(i*7+0x5b);}}if(current->mutation&2)for(i=0;i<7;i++)*constants[i]=(i+ordinal+1)*0.015625f;ordinal++;}
s32 func_150ADA20(void){u32 v=iv[(ni+current->seed)%11];ni++;effect();return (s32)v;}
f32 func_150ADA68(void){f32 v=fv[(nf+current->seed)%8];nf++;effect();return v;}
void*func_151303BC(void*p,u8 type,s32 size){u32 i;nfactory++;if(type!=2||size!=40||ordinal!=14)error=1;bytes(descriptor,p,112);if(!current->success)return 0;for(i=0;i<112;i++)output.bytes[i+16]=descriptor[i];output.bytes[0x9c]=0;return output.bytes;}
void*memcpy(void*d,const void*s,u32 n){ncopy++;if(d!=output.bytes+0xa8||n!=40||nfactory!=1)error=2;bytes(d,s,n);return d;}
static int run(void){u32 n,i;u8*answer;u8 params[16];params[1]=0xa7;params[12]=0xe3;
for(n=0;n<ROW_COUNT;n++){current=rows+n;position=current->position;velocity=current->velocity;for(i=0;i<256;i++)output.bytes[i]=0xa5;for(i=0;i<7;i++)bytes(constants[i],cb+i,4);ni=nf=ordinal=nfactory=ncopy=error=0;
answer=current->wrapped?func_15159BB0(position.x,position.y,position.z,(s32)0x8badf00du,0,0,params):func_15159890(&position,&velocity,(s32)0x8badf00du,(s32)0xfedcba98u);
if(answer!=(current->success?output.bytes:0)||ni!=8||nf!=6||ordinal!=14||nfactory!=1||ncopy!=current->success||error)return 10;
for(i=0;i<112;i++)if((i<92||(i>=96&&i<100))&&descriptor[i]!=current->descriptor[i])return 11;
if(current->success){for(i=0;i<40;i++)if(output.bytes[0xa8+i]!=current->payload[i])return 12;for(i=0;i<112;i++)if((i<92||(i>=96&&i<100))&&output.bytes[16+i]!=current->descriptor[i])return 13;}
for(i=0;i<256;i++)if(!(current->success&&((i>=16&&i<128)||i==0x9c||(i>=0xa8&&i<0xd0)))&&output.bytes[i]!=0xa5)return 14;
}return 0;}
'''
def main():
    target_packet.prepare()
    cases=list(g.corpus())+[g.Case(seed=seed,success=success,mutation=mutation,wrapped=True)for seed in range(8)for success in(0,1)for mutation in(0,2)];blob=bytearray()
    for c in cases:
        initial=g.fixture(c);_,desc,payload=g.reference(initial,c);g.compare(c,[('original',g.truth())])
        blob+=struct.pack('<4I',c.seed,c.success,c.mutation,c.wrapped)
        blob+=native(g.data(initial,g.INPUT,12),[(i,4)for i in(0,4,8)])
        blob+=native(g.data(initial,g.VELOCITY,12),[(i,4)for i in(0,4,8)])
        blob+=native(desc,DESC_FIELDS);blob+=native(payload,PAYLOAD_FIELDS)
    assert len(blob)==192*len(cases)
    fixture=r.O/'replay-native-rows.bin';fixture.write_bytes(blob);asm=r.O/'replay-native-rows.S'
    asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
    selected=extract();variants=[('selected',selected)]
    for name,old,new in(('flags','request.flags = 0x200005','request.flags = 0x200004'),('signed-remainder','(u32)func_150ADA20() % 25U','func_150ADA20() % 25'),('center','* 20.0f + 49.0f','* 20.0f + 48.0f'),('radius','+ D_800A63AC','+ D_800A63A8'),('payload-length','memcpy(created + 0xA8, &payload, sizeof(payload))','memcpy(created + 0xA8, &payload, sizeof(payload)-1)'),('pointer-return','return created;','return 0;')):
        assert old in selected,(name,old);variants.append((name,selected.replace(old,new)))
    results=[]
    for name,body in variants:
        for opt in(('-O0','-O2','-O3')if name=='selected'else('-O2',)):
            src=r.O/('replay-native-'+name+opt+'.c');exe=src.with_suffix('')
            src.write_text('#include <ultra64.h>\ns32 func_150ADA20(void);\nvoid *memcpy(void *,const void *,u32);\n'+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
            q=subprocess.run(native_command(opt,True)+['-fstrict-aliasing','-fno-inline','-Wno-unused-function',str(src),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True)
            (r.O/(src.stem+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not q.stderr
            assert(q.returncode==0)==(name=='selected'),(name,opt,q.returncode)
            results.append(dict(variant=name,optimization=opt,exit=q.returncode))
    report=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,effective_C_controls=len(variants)-1,
        SDK32_UBSan_strict_aliasing_no_inline=True,all_initialized96_request_bytes_and40_payload_bytes=True,
        native_padding_unspecified_guest_all112_bytes_checked=True,provider_mutations_and_constant_read_lifetimes=True,
        all_rows_original_ISA_checked=True,pointer_return_ABI_and_layout_assertions=True,native_original_C_caller_executions=32*3,results=results,
        fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
