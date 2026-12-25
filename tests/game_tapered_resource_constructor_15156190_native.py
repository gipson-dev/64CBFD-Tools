"""Actual SDK32 C compared with every object byte from an ISA-checked field model."""
import hashlib,json,struct,subprocess
from tools.experiments import game_tapered_resource_constructor_15156190_compile as r
from tools.experiments import game_tapered_resource_constructor_15156190_packet as target_packet
from tools.tests import game_tapered_resource_constructor_15156190_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
HEADER='#include <ultra64.h>\n#include "structs.h"\ntypedef struct { f32 x,y,z; } ResourceMotionVector;\n'
RUNTIME=r'''
typedef struct {u32 kind,slot,extra,context,outcome,zeroCalls;u8 input[60],after[60],initial[152],wanted[152];} Row;
extern const Row rows[ROW_COUNT];
typedef char ABI[(sizeof(void*)==4&&sizeof(Row)==448&&sizeof(TaperedResource15156190)==152&&sizeof(TaperedResourcePacket15156190)==60&&__builtin_offsetof(TaperedResource15156190,vertexTemplate)==88&&__builtin_offsetof(TaperedResource15156190,buffers)==136)?1:-1];
static TaperedResourcePacket15156190 packet;
static TaperedResource15156190 object;
static const Row*current;static u32 allocCalls,zeroCalls,error;
static void copybytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
void *func_15167A68(s32 type,s32 context,s32 size,s32 flag,u8 slot,u8 mode){
 allocCalls++;if(type!=(current->kind==1?83:44)||(u32)context!=current->context||(u32)size!=current->extra+152u||flag!=1||slot!=(u8)current->slot||mode!=1)error=1;
 copybytes(&packet,current->after,60);return current->outcome?&object:0;
}
void bzero(void*p,int n){u32 i;zeroCalls++;if(p!=object.buffers||n!=16){error=2;return;}for(i=0;i<16;i++)((u8*)p)[i]=0;}
static int run(void){u32 k,i;void*answer;
 for(k=0;k<ROW_COUNT;k++){
  current=rows+k;copybytes(&packet,current->input,60);copybytes(&object,current->initial,152);allocCalls=zeroCalls=error=0;
  answer=func_15156190(&packet,(u8)current->kind,(s32)current->extra,(u8)current->slot,(s32)current->context);
  if(error||allocCalls!=1||zeroCalls!=current->zeroCalls)return 21;
  if(answer!=(current->outcome?&object:0))return 22;
  for(i=0;i<152;i++)if(((u8*)&object)[i]!=current->wanted[i])return 23;
  for(i=0;i<60;i++)if(((u8*)&packet)[i]!=current->after[i])return 24;
 }return 0;
}
'''
def native_bytes(blob,fields):
    out=bytearray(blob)
    for off,n in fields:out[off:off+n]=out[off:off+n][::-1]
    return bytes(out)
def row(c, retail=None):
    assert not c.alias
    initial=g.fixture(c);after=dict(initial);g.effect(after,c);wanted,calls,answer=g.reference(initial,c)
    g.compare(c,[('original',g.truth() if retail is None else retail)])
    inp=[(x,4)for x in range(0,32,4)]+[(42,2),(44,2),(48,4),(54,2),(56,2)]
    # Initial object bytes are opaque. Only written scalar outputs receive native encoding.
    obj=bytearray(g.data(wanted,g.OUTPUT,152))
    if answer:obj=native_bytes(obj,[(x,4)for x in range(16,64,4)]+[(66,2),(68,2),(72,4),(78,2),(80,2)])
    return struct.pack('<6I',c.kind&255,c.slot&255,g.u32(c.extra),g.u32(c.context),bool(c.outcome),bool(c.outcome))+native_bytes(g.data(initial,g.INPUT,60),inp)+native_bytes(g.data(after,g.INPUT,60),inp)+g.data(initial,g.OUTPUT,152)+obj
def selected_text():return (target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text()
def extract(text=None):
    if text is None: text = selected_text()
    b=text.index('} TaperedResourcePacket15156190;')+len('} TaperedResourcePacket15156190;');a=text.rfind('typedef struct',0,b)
    e=text.index('} TaperedResource15156190;',b)+len('} TaperedResource15156190;')
    at=text.index('void *func_15156190(');end=text.index('\n}',at)+2
    return text[a:e]+'\nvoid *func_15167A68(s32,s32,s32,s32,u8,u8);\n'+text[at:end]
def main(live_output=None):
    if live_output is None:
        target_packet.prepare()
        out, retail, source = r.O, None, None
    else:
        out = live_output
        source = (r.C/r.SOURCE).read_text()
        retail = struct.unpack_from('>126I', (r.C/'conker.us.bin').read_bytes(), 0x183640)

    cases=[c for c in g.corpus()if not c.alias];blob=b''.join(row(c, retail)for c in cases);assert len(blob)==448*len(cases)
    fixture=out/'replay-native-rows.bin';fixture.write_bytes(blob)
    asm=out/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
    selected=extract(source);results=[]
    if live_output is not None:
        selected = '#include "cbfd_function_names.h"\n' + selected

    variants=[('selected',selected)]
    for label,old,new in(('wrong-color','input->endColor[0]','input->startColor[0]'),('wrong-type','type = 83','type = 82'),
                         ('wrong-cache-size','bzero(resource->buffers, 16)','bzero(resource->buffers, 12)'),('wrong-width','resource->width = input->width','resource->width = 0.0f'),
                         ('wrong-return','return resource;','return NULL;')):
        if live_output is not None:
            old = old.replace('input->', 'TAPERED_PACKET->')
            new = new.replace('input->', 'TAPERED_PACKET->')
        assert selected.count(old)==1;variants.append((label,selected.replace(old,new)))
    for label,body in variants:
        for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
            src=out/('replay-native-'+label+opt+'.c');exe=src.with_suffix('')
            src.write_text(HEADER+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START)
            cmd=native_command(opt,True)+['-fstrict-aliasing','-fno-inline',str(src),str(asm),'-o',str(exe)]
            q=subprocess.run(cmd,cwd=r.R,capture_output=True,text=True);(out/('replay-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            q=subprocess.run([str(exe)],cwd=r.R,capture_output=True,text=True);assert not(q.stdout or q.stderr)
            assert (q.returncode==0)==(label=='selected'),(label,opt,q.returncode)
            results.append(dict(variant=label,optimization=opt,exit=q.returncode))
    report=dict(function=r.FN,cases=len(cases),selected_executions=len(cases)*3,actual_selected_C_extracted=True,
        SDK32_UBSan_strict_aliasing_no_inline=True,all_object_and_input_bytes_checked=True,all_rows_original_ISA_checked=True,
        input_provider_mutation_and_failure=True,return_ABI=True,guest_aliases_separately_checked=True,
        fixture_SHA256=hashlib.sha256(blob).hexdigest(),effective_C_controls=5,results=results,source_installed=live_output is not None or target_packet.installed(),matching_credit=0)
    (out/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
