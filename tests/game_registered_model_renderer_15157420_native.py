"""Actual SDK32 renderer C checked against full ISA-validated state images."""
import hashlib,json,struct,subprocess
from tools.experiments import game_registered_model_renderer_15157420_compile as r
from tools.experiments import game_registered_model_renderer_15157420_packet as target_packet
from tools.tests import game_registered_model_renderer_15157420_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
HEADER='''#include <ultra64.h>
#include "structs.h"
extern u32 D_800A4AC8[];
extern u8 D_800BE9C0;
Gfx *func_15142B7C(Gfx *, u32, u32);
Gfx *func_15142C10(Gfx *, s32, s32, s32, s32, u8 *);
Gfx *func_15142CF0(Gfx *, s32, s32, s32, s32, s32, s32, u8 *);
Gfx *func_1513F4E4(Gfx *, u8, u8 *);
Gfx *func_15142FBC(Gfx *, u32, u32, u8 *);
'''
RUNTIME=r'''
typedef struct {u32 target,count,args[14],mask,values[10];} Call;
typedef struct {
 u32 view,accepted,mutation,seed,returned,count,page,wantedPage,home;
 Call calls[10];
 u8 initialOwner[288],wantedOwner[288],initialAttachment[1016],wantedAttachment[1016];
 u8 initialOutput[4096],wantedOutput[4096],initialTable[2048],wantedTable[2048];
 u8 initialLists[1024],wantedLists[1024],initialVisibility[4],wantedVisibility[4];
} Row;
extern const Row rows[ROW_COUNT];
typedef char ABI[(sizeof(void*)==4&&sizeof(Row)==18068&&sizeof(ModelResource15157420)==288&&sizeof(ModelAttachment15157420)==1016&&sizeof(Call)==108&&__builtin_offsetof(ModelResource15157420,lightingDescriptor)==252)?1:-1];
static ModelResource15157420 object;static ModelAttachment15157420 attachment;static ModelVisibility15157420 visibility;
static Gfx commands[512];static Gfx*lists[256];static u8 actor[16];
u32 D_800A4AC8[512];u8 D_800BE9C0;
Gfx D_80083740[1],D_800838C0[1],D_80083A40[1],D_80083BC0[1];
static const Row*current;static u32 ordinal,error,initialized;static void*escaped[10];
static void copybytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 word(const void*p){u32 v;copybytes(&v,p,4);return v;}
static void putword(void*p,u32 v){copybytes(p,&v,4);}
static int failure(u32 code,u32 row,u32 offset,u32 actual,u32 wanted){u32 v[5]={code,row,offset,actual,wanted};s32 result;__asm__ volatile("int $0x80":"=a"(result):"0"(4),"b"(1),"c"(v),"d"(20):"memory");return code;}
static u32 address(const void*p){u32 a=(u32)p;u32 i;
 if(a>=(u32)&object&&a<(u32)&object+288)return 0x30000u+a-(u32)&object;
 if(a>=(u32)&attachment&&a<(u32)&attachment+1016)return 0x90000u+a-(u32)&attachment;
 if(a>=(u32)&visibility&&a<(u32)&visibility+4)return 0x50000u+a-(u32)&visibility;
 if(a>=(u32)lists&&a<(u32)lists+1024)return 0x60000u+a-(u32)lists;
 if(a>=(u32)actor&&a<(u32)actor+16)return 0x71000u+a-(u32)actor;
 if(a>=(u32)commands&&a<(u32)commands+4096)return 0x80000u+a-(u32)commands;
 for(i=0;i<10;i++)if(escaped[i]&&p==escaped[i])return current->home-(i==0?5:i==1?23:i<6?8+(i-2)*2:16+(i-6)*2);
 if(p==D_80083740)return 0x80083740u;if(p==D_800838C0)return 0x800838C0u;
 if(p==D_80083A40)return 0x80083A40u;if(p==D_80083BC0)return 0x80083BC0u;
 return a;
}
static void record(u32 target,u32 n,const u32*a){u32 i,mask=0;const Call*c;
 if(ordinal>=current->count){error=1;return;}c=current->calls+ordinal;
 if(c->target!=target||c->count!=n)error=2;
 for(i=0;i<n;i++)if(c->args[i]!=a[i])error=3;
 for(i=0;i<10;i++)if(initialized&(1u<<i)){
  u32 v=i<2?*(u8*)escaped[i]:(u16)*(s16*)escaped[i];mask|=1u<<i;if(v!=c->values[i])error=4;
 }
 if(mask!=c->mask)error=5;ordinal++;
}
static void effect(u32 target,Gfx*out){u32 i,mode=current->mutation;
 if(mode&1)for(i=0;i<10;i++)if(escaped[i]){
  u32 value=i==1?current->accepted:i==0?(ordinal+current->seed)&1:((ordinal&1)?0x8000:0)+ordinal*37+current->seed;
  if(i<2)*(u8*)escaped[i]=(u8)value;else*(s16*)escaped[i]=(s16)value;initialized|=1u<<i;
 }
 if(target>=0x15200000u&&target<0x15200010u){*(u8*)escaped[1]=(u8)current->accepted;initialized|=2;}
 if(mode&2){
  object.flags^=0x46;object.material^=0x55;object.colors[3]^=0x80;object.colors[7]^=0x40;
  object.textureIndex=(object.textureIndex+1)&255;D_800A4AC8[object.textureIndex*2+1]=0xA5000000u+ordinal;
  D_800BE9C0=(D_800BE9C0+1)&3;attachment.pages[D_800BE9C0]=(void*)(0x73000u+ordinal*16);
 }
 if(target<0x15200000u&&target!=0x151441A4u&&target!=0x151442FCu){out->words.w0=0xA0000000u|ordinal;out->words.w1=0xB0000000u|(target&65535);}
}
static void colors(u32 target,s16*a,s16*b,s16*c,s16*d,const u32*v){s16*out[4]={a,b,c,d};u32 i,mode=v[9]&255,scale=v[8]&255,values[4];
 if(target==0x151441A4u){
  if(mode==2)for(i=0;i<4;i++)values[i]=v[i+4];
  else if(mode==0)for(i=0;i<4;i++)values[i]=0;
  else if(mode==1){values[0]=values[1]=values[2]=0;values[3]=v[7];}
  else{for(i=0;i<3;i++)values[i]=v[i]*scale>>8;values[3]=0;}
 }else{
  if(mode==2||mode==3||mode==13){for(i=0;i<3;i++)values[i]=v[i];values[3]=mode==13?0:v[3];}
  else if(mode==0){for(i=0;i<4;i++)values[i]=0;}
  else if(mode==1){values[0]=values[1]=values[2]=scale;values[3]=0;}
  else if(mode==7||mode==12||mode==8){values[0]=values[1]=values[2]=0;values[3]=mode==8?v[3]:v[7];}
  else if(mode==6){for(i=0;i<3;i++)values[i]=v[i];values[3]=v[7];}
  else if(mode==10||mode==11){for(i=0;i<3;i++)values[i]=v[i+4];values[3]=mode==11?v[3]:v[7];}
  else{values[0]=values[1]=values[2]=scale;values[3]=mode==9?v[7]:v[3]*v[7]>>8;}
 }
 for(i=0;i<4;i++)*out[i]=(s16)values[i];
}
static void color_call(u32 target,s16*a,s16*b,s16*c,s16*d,u8 i0,u8 i1,u8 i2,u8 i3,u8 d0,u8 d1,u8 d2,u8 d3,u8 scale,s32 mode){
 u32 offset=target==0x151441A4u?2:6;u32 i;void*out[4]={a,b,c,d};u32 args[14];u32 values[10]={i0,i1,i2,i3,d0,d1,d2,d3,scale,(u32)mode};
 for(i=0;i<4;i++){escaped[offset+i]=out[i];args[i]=address(out[i]);}for(i=0;i<10;i++)args[4+i]=values[i];record(target,14,args);
 colors(target,a,b,c,d,values);initialized|=15u<<offset;effect(target,0);
}
void func_151441A4(s16*a,s16*b,s16*c,s16*d,u8 i0,u8 i1,u8 i2,u8 i3,u8 d0,u8 d1,u8 d2,u8 d3,u8 scale,s32 mode){color_call(0x151441A4,a,b,c,d,i0,i1,i2,i3,d0,d1,d2,d3,scale,mode);}
void func_151442FC(s16*a,s16*b,s16*c,s16*d,u8 i0,u8 i1,u8 i2,u8 i3,u8 d0,u8 d1,u8 d2,u8 d3,u8 scale,s32 mode){color_call(0x151442FC,a,b,c,d,i0,i1,i2,i3,d0,d1,d2,d3,scale,mode);}
Gfx *func_15142B7C(Gfx*p,u32 a,u32 b){u32 v[3]={address(p),a,b};record(0x15142B7C,3,v);effect(0x15142B7C,p);return p+1;}
Gfx *func_15142C10(Gfx*p,s32 a,s32 b,s32 c,s32 d,u8*s){u32 v[6];escaped[0]=s;initialized|=1;v[0]=address(p);v[1]=a;v[2]=b;v[3]=c;v[4]=d;v[5]=address(s);record(0x15142C10,6,v);effect(0x15142C10,p);return p+1;}
Gfx *func_15142CF0(Gfx*p,s32 a,s32 b,s32 c,s32 d,s32 e,s32 f,u8*s){u32 v[8];escaped[0]=s;initialized|=1;v[0]=address(p);v[1]=a;v[2]=b;v[3]=c;v[4]=d;v[5]=e;v[6]=f;v[7]=address(s);record(0x15142CF0,8,v);effect(0x15142CF0,p);return p+1;}
Gfx *func_1513F4E4(Gfx*p,u8 a,u8*s){u32 v[3];escaped[0]=s;initialized|=1;v[0]=address(p);v[1]=a;v[2]=address(s);record(0x1513F4E4,3,v);effect(0x1513F4E4,p);return p+1;}
Gfx *func_15142FBC(Gfx*p,u32 a,u32 b,u8*s){u32 v[4];escaped[0]=s;initialized|=1;v[0]=address(p);v[1]=a;v[2]=b;v[3]=address(s);record(0x15142FBC,4,v);effect(0x15142FBC,p);return p+1;}
Gfx *func_151462C8(Gfx*p,void*d,u8 mode,u8*actor,u8 slot,s16 view,struct17*position,u8 flags,s32 extra){u32 v[9]={address(p),address(d),mode,address(actor),slot,(u32)(s32)view,address(position),flags,(u32)extra};record(0x151462C8,9,v);effect(0x151462C8,p);return p+1;}
static Gfx*pre(Gfx*p,void*o,s16 view,u8*s,u8*a,u32 id){u32 v[5];escaped[0]=s;escaped[1]=a;initialized|=1;v[0]=address(p);v[1]=address(o);v[2]=(u32)(s32)view;v[3]=address(s);v[4]=address(a);record(0x15200000u+id*4,5,v);effect(0x15200000u+id*4,p);return p+1;}
static Gfx*post(Gfx*p,void*o,s16 view,u8*s,u32 id){u32 v[4];escaped[0]=s;initialized|=1;v[0]=address(p);v[1]=address(o);v[2]=(u32)(s32)view;v[3]=address(s);record(0x15200100u+id*4,4,v);effect(0x15200100u+id*4,p);return p+1;}
#define CALLBACKS(i) static Gfx*pre##i(Gfx*p,void*o,s16 v,u8*s,u8*a){return pre(p,o,v,s,a,i);} static Gfx*post##i(Gfx*p,void*o,s16 v,u8*s){return post(p,o,v,s,i);}
CALLBACKS(0) CALLBACKS(1) CALLBACKS(2) CALLBACKS(3)
Gfx*(*D_8008ADBC[])(Gfx*,void*,s16,u8*,u8*)={pre0,pre1,pre2,pre3};
Gfx*(*D_8008ADCC[])(Gfx*,void*,s16,u8*)={post0,post1,post2,post3};
static void setup(void){u32 i;
 copybytes(&object,current->initialOwner,288);copybytes(&attachment,current->initialAttachment,1016);copybytes(&visibility,current->initialVisibility,4);
 copybytes(commands,current->initialOutput,4096);copybytes(D_800A4AC8,current->initialTable,2048);copybytes(lists,current->initialLists,1024);
 object.lightingActor=actor;if(object.visibility)object.visibility=&visibility;object.attachment=&attachment;object.displayLists=lists;
 D_800BE9C0=(u8)current->page;ordinal=error=initialized=0;for(i=0;i<10;i++)escaped[i]=0;
}
static int run(void){u32 n,i;Gfx*end;u8 packed[288];
 for(n=0;n<ROW_COUNT;n++){current=rows+n;setup();end=func_15157420(commands,&object,(s16)current->view);
  if(error||ordinal!=current->count)return 21;if(address(end)!=current->returned)return 22;if(D_800BE9C0!=current->wantedPage)return 29;
  copybytes(packed,&object,288);putword(packed+76,address(object.lightingActor));putword(packed+96,address(object.visibility));putword(packed+104,address(object.attachment));putword(packed+108,address(object.displayLists));
  for(i=0;i<288;i++)if(packed[i]!=current->wantedOwner[i])return 23;
  for(i=0;i<1016;i++)if(((u8*)&attachment)[i]!=current->wantedAttachment[i])return failure(24,n,i,((u8*)&attachment)[i],current->wantedAttachment[i]);
  for(i=0;i<1024;i++)if(address((void*)word((u8*)commands+i*4))!=word(current->wantedOutput+i*4))return 25;
  for(i=0;i<2048;i++)if(((u8*)D_800A4AC8)[i]!=current->wantedTable[i])return 26;
  for(i=0;i<1024;i++)if(((u8*)lists)[i]!=current->wantedLists[i])return 27;
  for(i=0;i<4;i++)if(((u8*)&visibility)[i]!=current->wantedVisibility[i])return 28;
 }return 0;
}
'''
def native(blob,fields):
    out=bytearray(blob)
    for off,n in fields:out[off:off+n]=out[off:off+n][::-1]
    return out
def array(blob):return native(blob,[(i,4)for i in range(0,len(blob),4)])
def row(c):
    assert not c.alias
    initial=g.fixture(c);wanted,calls,answer,snapshots=g.reference(initial,c);g.compare(c,[('original',g.truth())])
    assert len(calls)<=10
    block=bytearray(struct.pack('<9I',g.u32(c.view),c.accepted,c.mutation,c.seed,answer,len(calls),c.page,wanted[g.PAGE],g.STACK+c.phase))
    for i in range(10):
        target,args=calls[i]if i<len(calls)else(0,());values=[0]*10;mask=0
        if i<len(snapshots):
            for key,p,n,value in snapshots[i]:
                slot=0 if key=='sync'else 1 if key=='accepted'else 2+int(key[1])if key[0]=='e'else 6+int(key[1]);mask|=1<<slot;values[slot]=value
        block+=struct.pack('<27I',target,len(args),*args,*([0]*(14-len(args))),mask,*values)
    owner_fields=[(i,4)for i in(32,36,40,44,52,56,76,84,88,92,96,104,108,116)]
    for base,size,fields in((g.OWNER,288,owner_fields),(g.ATTACH,1016,[(0x3E8+i*4,4)for i in range(4)]),
                            (g.OUTPUT,4096,[(i,4)for i in range(0,4096,4)]),(g.TABLE,2048,[(i,4)for i in range(0,2048,4)]),
                            (g.LISTS,1024,[(i,4)for i in range(0,1024,4)]),(g.VIS,4,[(2,2)])):
        block+=native(g.data(initial,base,size),fields);block+=native(g.data(wanted,base,size),fields)
    assert len(block)==18068,len(block)
    return block
def selected_text():return (target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text()
def extract():
    text=selected_text();end=text.index('} ModelResource15157420;')+len('} ModelResource15157420;');a=text.rfind('typedef struct',0,text.index('} ModelVisibility15157420;'))
    start=text.index('Gfx *func_15157420(');finish=text.index('\n}',start)+2
    return text[a:end]+'\n'+text[end:start]+text[start:finish]
def main():
    target_packet.prepare()
    cases=list(g.corpus());fixture=r.O/'replay-native-rows.bin';blob=b''.join(row(c)for c in cases);fixture.write_bytes(blob)
    asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
    selected=extract();results=[];variants=[('selected',selected)]
    for label,old,new in(('wrong-pre-rejection','if (accepted == 0)','if (accepted == 2)'),('wrong-visibility-bit','(1 << view)','(2 << view)'),
                         ('wrong-color-input','owner->colors[0]','owner->colors[1]'),('wrong-material','owner->material,','0,'),
                         ('wrong-segment-number','output++, 3,','output++, 2,'),('wrong-list-count','index < owner->displayListCount','index + 1 < owner->displayListCount'),
                         ('cached-environment','output = func_15142C10(output,','environmentR = 0; output = func_15142C10(output,')):
        assert old in selected;variants.append((label,selected.replace(old,new)))
    for label,body in variants:
        for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
            src=r.O/('replay-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text(HEADER+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
            q=subprocess.run(native_command(opt,True)+['-fstrict-aliasing','-fno-inline',str(src),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True)
            (r.O/('replay-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            q=subprocess.run([str(exe)],cwd=r.R,capture_output=True)
            if q.stdout:print(json.dumps(dict(native_diagnostic=list(struct.unpack('<5I',q.stdout)),variant=label,optimization=opt)),flush=True)
            assert not q.stderr
            assert(q.returncode==0)==(label=='selected'),(label,opt,q.returncode)
            results.append(dict(variant=label,optimization=opt,exit=q.returncode))
    report=dict(function=r.FN,cases=len(cases),selected_executions=len(cases)*3,effective_C_controls=len(variants)-1,
        actual_selected_C_extracted=True,SDK32_UBSan_strict_aliasing_no_inline=True,all_object_attachment_output_table_list_and_visibility_bytes_checked=True,
        initialized_escaped_output_snapshots_checked=True,all_rows_original_ISA_checked=True,results=results,
        fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
