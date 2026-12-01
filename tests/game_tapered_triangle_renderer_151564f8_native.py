"""Actual SDK32 C against full byte images independently checked with retail ISA."""
import hashlib,json,resource,struct,subprocess
from tools.experiments import game_tapered_triangle_renderer_151564f8_compile as r
from tools.experiments import game_tapered_triangle_renderer_151564f8_packet as target_packet
from tools.tests import game_tapered_triangle_renderer_151564f8_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START

HEADER='''#include <ultra64.h>
#include "structs.h"
typedef struct {f32 x,y,z;} ResourceMotionVector;
'''
RUNTIME=r'''
typedef struct {
 u32 view,flags,fresh,page,shape,mutation,phase,seed,callCount,returned;
 u32 calls[8][10],snapshots[8][3];
 u8 initialOwner[152],wantedOwner[152],initialCameras[96],wantedCameras[96];
 u8 wantedBuffer[256],wantedAlternate[256],wantedOutput[512],wantedTable[2048];
 u32 wantedViewBase;
} Row;
extern const Row rows[ROW_COUNT];
typedef char ABI[(sizeof(void*)==4&&sizeof(Row)==ROW_BYTES&&sizeof(TaperedTriangleOwner151564F8)==152&&__builtin_offsetof(TaperedTriangleOwner151564F8,vertexTemplate)==0x58&&__builtin_offsetof(TaperedTriangleOwner151564F8,buffers)==0x88&&sizeof(struct108)==0x9A0&&__builtin_offsetof(struct108,unk2F8)==0x2F8)?1:-1];
static TaperedTriangleOwner151564F8 object;
static Vtx buffer[16],alternate[16];static Gfx commands[64];
static struct108 primaryViews[4],otherViews[4];
struct108 *D_800DBFF0;u32 D_800A4AC8[512];
static const Row *current;static u32 ordinal,error,copies;
static Vtx **savedCursor;static u8 *savedFresh,*savedSync;
static void copybytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 word(const void*p){u32 v;copybytes(&v,p,4);return v;}
static void putword(void*p,u32 v){copybytes(p,&v,4);}
static f32 real(u32 v){f32 f;copybytes(&f,&v,4);return f;}
f32 sqrtf(f32 v){f32 result;__asm__("sqrtss %1,%0":"=x"(result):"x"(v));return result;}
static u32 address(const void*p){u32 a=(u32)p;
 if(a>=(u32)&object&&a<(u32)&object+sizeof(object))return 0x30000u+a-(u32)&object;
 if(a>=(u32)buffer&&a<(u32)buffer+sizeof(buffer))return 0x70000u+a-(u32)buffer;
 if(a>=(u32)alternate&&a<(u32)alternate+sizeof(alternate))return 0x71000u+a-(u32)alternate;
 if(a>=(u32)commands&&a<(u32)commands+sizeof(commands))return 0x80000u+a-(u32)commands;
 if(a>=(u32)primaryViews&&a<(u32)(primaryViews+4))return 0x90000u+a-(u32)primaryViews;
 if(a>=(u32)otherViews&&a<(u32)(otherViews+4))return 0xA0000u+a-(u32)otherViews;
 return a;
}
static void record(u32 target,u32 n,const u32*a){u32 i;
 if(ordinal>=current->callCount){error=1;return;}
 if(current->calls[ordinal][0]!=target||current->calls[ordinal][1]!=n)error=2;
 for(i=0;i<n;i++)if(current->calls[ordinal][i+2]!=a[i])error=3;
 if(target!=0x151D5D60u){
  u32 values[3]={address(*savedCursor),*savedFresh,savedSync?*savedSync:0};
  for(i=0;i<3;i++)if(values[i]!=current->snapshots[ordinal][i])error=4;
 }
 ordinal++;
}
static void effect(u32 target){u32 i;u32 mode=current->mutation;s16 view=(s16)current->view;
 if(target==0x151D5D60u&&(mode&1)){object.flags^=6;object.material^=0xFF55;D_800DBFF0=otherViews;}
 if(target==0x10022EC0u&&copies==1&&(mode&2)){object.buffers[view]=alternate;D_800DBFF0=otherViews;}
 if(target==0x15142B7Cu&&(mode&4)){object.alpha^=0x55;object.flags^=6;object.material^=0xAA33;D_800DBFF0=otherViews;}
 if(target==0x15142C10u&&(mode&8)){
  object.width=-1.5f;object.start.x=7.25f;object.start.y=-3.5f;object.start.z=4.75f;
  object.end.x=2.0f;object.end.y=1.0f;object.end.z=-2.0f;
  for(i=0;i<4;i++){
   primaryViews[i].unk2F8=otherViews[i].unk2F8=3.0f;
   primaryViews[i].unk2FC=otherViews[i].unk2FC=-2.0f;
   primaryViews[i].unk300=otherViews[i].unk300=7.0f;
  }
 }
 if(target==0x1513F4E4u&&(mode&16))for(i=0;i<512;i++)D_800A4AC8[i]=0x10203040u^(i*0x01010101u);
 if(target==0x15142FBCu&&(mode&32))*savedCursor=(Vtx*)((u8*)alternate+96);
}
static Gfx*emit(u32 t,Gfx*p){p->words.w0=0xAA000000u|(t&0xFFFFFFu);p->words.w1=0x12345678u;return p+1;}
void func_151D5D60(void*p,s16 view,s32 bytes,Vtx**cursor,u8*fresh){
 u32 a[5]={address(p),(u32)(s32)view,(u32)bytes,0xFFFF0001u,0xFFFF0002u};record(0x151D5D60u,5,a);
 savedCursor=cursor;savedFresh=fresh;
 if(current->fresh)object.buffers[view]=buffer;
 *cursor=(Vtx*)((u8*)buffer+(current->page==0?48:0));*fresh=(u8)current->fresh;effect(0x151D5D60u);
}
void *memcpy(void*d,const void*s,size_t n){
 u32 a[3]={address(d),address(s),(u32)n};record(0x10022EC0u,3,a);copybytes(d,s,n);copies++;effect(0x10022EC0u);return d;
}
Gfx *func_15142B7C(Gfx*p,u32 flags,u32 mode){u32 a[3]={address(p),flags,mode};record(0x15142B7Cu,3,a);effect(0x15142B7Cu);return emit(0x15142B7Cu,p);}
Gfx *func_15142C10(Gfx*p,s32 red,s32 green,s32 blue,s32 alpha,u8*sync){
 u32 a[6]={address(p),(u32)red,(u32)green,(u32)blue,(u32)alpha,0xFFFF0003u};savedSync=sync;record(0x15142C10u,6,a);effect(0x15142C10u);(*sync)++;return emit(0x15142C10u,p);
}
Gfx *func_15142CF0(Gfx*p,s32 a1,s32 a2,s32 a3,s32 a4,s32 a5,s32 a6,u8*sync){
 u32 a[8]={address(p),(u32)a1,(u32)a2,(u32)a3,(u32)a4,(u32)a5,(u32)a6,0xFFFF0003u};savedSync=sync;record(0x15142CF0u,8,a);effect(0x15142CF0u);(*sync)++;return emit(0x15142CF0u,p);
}
Gfx *func_1513F4E4(Gfx*p,u8 material,u8*sync){u32 a[3]={address(p),material,0xFFFF0003u};savedSync=sync;record(0x1513F4E4u,3,a);effect(0x1513F4E4u);(*sync)++;return emit(0x1513F4E4u,p);}
Gfx *func_15142FBC(Gfx*p,u32 flags,u32 texture,u8*sync){u32 a[4]={address(p),flags,texture,0xFFFF0003u};savedSync=sync;record(0x15142FBCu,4,a);effect(0x15142FBCu);(*sync)++;return emit(0x15142FBCu,p);}
static void reverse(u8*p,u32 n){u32 i;for(i=0;i<n/2;i++){u8 v=p[i];p[i]=p[n-1-i];p[n-1-i]=v;}}
static void vertex_bytes(u8*p,u32 count){u32 i,j;for(i=0;i<count;i++)for(j=0;j<6;j++)reverse(p+i*16+j*2,2);}
static void owner_bytes(u8*p){u32 i;
 for(i=0x10;i<0x40;i+=4)reverse(p+i,4);reverse(p+0x42,2);reverse(p+0x44,2);reverse(p+0x48,4);vertex_bytes(p+0x58,3);
}
static int equal(const u8*a,const u8*b,u32 n){u32 i;for(i=0;i<n;i++)if(a[i]!=b[i])return 0;return 1;}
static u32 wireword(const u8*p){return((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static void initialize(void){u32 i,j;u8*o=(u8*)&object;
 copybytes(o,current->initialOwner,152);owner_bytes(o);
 for(i=0;i<4;i++)object.buffers[i]=current->fresh?NULL:buffer;
 for(i=0;i<sizeof(buffer);i++){((u8*)buffer)[i]=((u8*)alternate)[i]=(u8)(i*29+current->seed*11+91);}
 vertex_bytes((u8*)buffer,16);vertex_bytes((u8*)alternate,16);
 for(i=0;i<sizeof(commands);i++)((u8*)commands)[i]=(u8)(i*29+current->seed*11+91);
 for(i=0;i<sizeof(commands);i+=4)reverse((u8*)commands+i,4);
 for(i=0;i<512;i++){
  u8 bytes[4];for(j=0;j<4;j++)bytes[j]=(u8)((i*4+j)*29+current->seed*11+91);D_800A4AC8[i]=wireword(bytes);
 }
 for(i=0;i<8;i++){
  struct108*v=i<4?&primaryViews[i]:&otherViews[i-4];
  v->unk2F8=real(wireword(current->initialCameras+i*12));v->unk2FC=real(wireword(current->initialCameras+i*12+4));v->unk300=real(wireword(current->initialCameras+i*12+8));
 }
 D_800DBFF0=primaryViews;ordinal=error=copies=0;savedCursor=NULL;savedFresh=savedSync=NULL;
}
static int validate(void){u8 temporary[2048];u32 i,j;
 copybytes(temporary,&object,152);owner_bytes(temporary);
 for(i=0;i<4;i++){u32 p=address(object.buffers[i]);putword(temporary+0x88+i*4,p);reverse(temporary+0x88+i*4,4);}
 if(!equal(temporary,current->wantedOwner,152))return 10;
 copybytes(temporary,buffer,256);vertex_bytes(temporary,16);if(!equal(temporary,current->wantedBuffer,256))return 11;
 copybytes(temporary,alternate,256);vertex_bytes(temporary,16);if(!equal(temporary,current->wantedAlternate,256))return 12;
 copybytes(temporary,commands,512);
 for(i=0;i<64;i++){
  if(word(temporary+i*8)==0x01003006u)putword(temporary+i*8+4,address((void*)word(temporary+i*8+4)));
  reverse(temporary+i*8,4);reverse(temporary+i*8+4,4);
 }
 if(!equal(temporary,current->wantedOutput,512))return 13;
 for(i=0;i<8;i++){
  struct108*v=i<4?&primaryViews[i]:&otherViews[i-4];u32 words[3]={word(&v->unk2F8),word(&v->unk2FC),word(&v->unk300)};
  for(j=0;j<sizeof(*v);j++)if((j<0x2F8||j>=0x304)&&((const u8*)v)[j]!=0)return 17;
  for(j=0;j<3;j++){putword(temporary+i*12+j*4,words[j]);reverse(temporary+i*12+j*4,4);}
 }
 if(!equal(temporary,current->wantedCameras,96))return 14;
 for(i=0;i<512;i++){putword(temporary+i*4,D_800A4AC8[i]);reverse(temporary+i*4,4);}
 if(!equal(temporary,current->wantedTable,2048))return 15;
 if(address(D_800DBFF0)!=current->wantedViewBase)return 16;
 return 0;
}
'''
HARNESS=r'''
int run(void){u32 row;Gfx*answer;int result;
 for(row=0;row<ROW_COUNT;row++){
  current=&rows[row];initialize();answer=func_151564F8(commands,&object,(s16)current->view);
  if(error||ordinal!=current->callCount||address(answer)!=current->returned)return 1;
  result=validate();if(result)return result;
 }
 return 0;
}
'''

def main():
    target_packet.prepare()
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();at=text.index('Gfx *func_151564F8(');end=text.index('\n}',at)+2;body=text[at:end]
    marker=text.index('} TaperedTriangleOwner151564F8;');start=text.rfind('typedef struct',0,marker);declarations=text[start:at]
    rows=[];count=0
    for c in g.corpus():
        initial=g.fixture(c);wanted,calls,returned=g.reference(initial,c);m=g.Oracle(g.truth(),initial,c).run()
        assert m.calls==calls and g.public(m.memory)==g.public(wanted)and m.r[2]==returned
        words=[]
        for (target,args),snapshot in zip(calls,m.call_snapshots):
            values=list(args)
            if target==g.ALLOC:values[3:]=[0xFFFF0001,0xFFFF0002]
            elif target in(g.PRIM,g.ENV,g.MATERIAL,g.TEXTURE):values[-1]=0xFFFF0003
            words.append([target,len(args),*values,*([0]*(8-len(args)))])
        words.extend([[0]*10]*(8-len(words)));snapshots=list(m.call_snapshots)+[(0,0,0)]*(8-len(calls))
        integers=[g.u32(v)for v in(c.view,c.flags,c.fresh,c.page,c.shape,c.mutation,c.phase,c.seed,len(calls),returned)]
        row=struct.pack('<10I',*integers)+b''.join(struct.pack('<10I',*v)for v in words)+b''.join(struct.pack('<3I',*v)for v in snapshots)
        row+=g.data(initial,g.OWNER,152)+g.data(wanted,g.OWNER,152)
        for image in(initial,wanted):row+=b''.join(g.data(image,base+i*0x9A0+0x2F8,12)for base in(g.VIEWS,g.OTHER)for i in range(4))
        row+=g.data(wanted,g.BUFFER,256)+g.data(wanted,g.ALT,256)+g.data(wanted,g.OUTPUT,512)+g.data(wanted,g.TABLE,2048)+struct.pack('<I',g.get(wanted,g.VIEW_GLOBAL))
        assert len(row)==4028;rows.append(row);count+=1
    rowfile=r.O/'replay-native-fixture-rows.bin';rowfile.write_bytes(b''.join(rows));asm=r.O/'replay-native-fixture-rows.S'
    asm.write_text('.section .rodata\n.balign 4\n.global rows\n.type rows,@object\nrows:\n.incbin "'+rowfile.relative_to(r.R).as_posix()+'"\n.size rows,.-rows\n.section .note.GNU-stack,"",@progbits\n')
    variants=[('selected-'+opt[1:],body,opt,True)for opt in('-O0','-O2','-O3')]
    for label,old,new in(
        ('wrong-cross-product','delta.unk4 * ray.unk8 - ray.unk4 * delta.unk8','ray.unk4 * delta.unk8 - delta.unk4 * ray.unk8'),
        ('wrong-width','owner->width / length','(owner->width * 0.5f) / length'),
        ('missing-zero-case','magnitude == 0.0f','magnitude < 0.0f'),
        ('wrong-material-byte','(owner->material & 0xFF00) >> 8','(owner->material & 0xFF00) >> 7'),
        ('wrong-vertex-count','gSPVertex(output++, cursor, 3, 0)','gSPVertex(output++, cursor, 4, 0)'),
        ('wrong-winding','gSP1Triangle(output++, 0, 1, 2, 0)','gSP1Triangle(output++, 0, 2, 1, 0)'),
        ('signed-alpha','0, 0, 0, owner->alpha, &sync','0, 0, 0, (s8)owner->alpha, &sync')):
        assert old in body,label;variants.append((label,body.replace(old,new),'-O2',False))
    cached=body.replace('    Vtx *cursor;','    Vtx *cursor, *cached;').replace('view, 0x30, &cursor, &fresh);','view, 0x30, &cursor, &fresh);\n    cached = cursor;')
    tail=cached.index('    cursor[0].v.ob[0]');cached=cached[:tail]+cached[tail:].replace('cursor','cached');variants.append(('cached-escaped-cursor',cached,'-O2',False))
    line='    camera = (struct17 *)&D_800DBFF0[view].unk2F8;';assert body.count(line)==1
    late=body.replace(line,'').replace('    delta.unk0 =',line+'\n    delta.unk0 =',1);variants.append(('late-camera-pointer',late,'-O2',False))
    line='    materialHigh = (owner->material & 0xFF00) >> 8;';assert body.count(line)==1
    late=body.replace(line,'').replace('    output = func_1513F4E4(',line+'\n    output = func_1513F4E4(',1);variants.append(('late-material-byte',late,'-O2',False))
    runtime=RUNTIME.replace('ROW_COUNT',str(count)).replace('ROW_BYTES','4028');harness=HARNESS.replace('ROW_COUNT',str(count));results=[]
    for label,b,opt,valid in variants:
        path=r.O/('replay-native-'+label+'.c');exe=path.with_suffix('');path.write_text(HEADER+declarations+runtime+'\n'+b+'\n'+harness+'\n'+START)
        q=subprocess.run(native_command(opt)+['-mstackrealign','-fstrict-aliasing','-fno-inline','-fno-builtin','-o',str(exe),str(path),str(asm)],cwd=r.R,capture_output=True,text=True)
        (r.O/('replay-native-'+label+'.compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr[-2000:])
        def disable_core():resource.setrlimit(resource.RLIMIT_CORE,(0,0))
        q=subprocess.run([str(exe)],cwd=r.R,capture_output=True,timeout=20,preexec_fn=disable_core)
        assert(q.returncode==0)==valid,(label,q.returncode,q.stderr);results.append(dict(name=label,profile=opt,expected_pass=valid,exit=q.returncode))
    report=dict(function=r.FN,cases_per_profile=count,profiles=3,executions=count*3,effective_source_controls=10,
        actual_C_body_SHA256=hashlib.sha256(body.encode()).hexdigest(),fixture_rows_SHA256=hashlib.sha256(rowfile.read_bytes()).hexdigest(),
        complete_owner_buffer_alternate_commands_cameras_texture_and_view_pointer_bytes_checked=True,
        initialized_helper_outputs_and_retained_private_pointer_snapshots_checked=True,actual_SDK_vertex_and_triangle_macros=True,
        all_native_rows_rechecked_with_original_ISA=True,SDK32_layout_and_ABI=True,UBSan_strict_aliasing_no_inline=True,
        finite_RNE_and_defined_float_to_integer_cast_scope=True,results=results,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
