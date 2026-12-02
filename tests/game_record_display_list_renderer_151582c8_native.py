"""Compile actual SDK32 C at three optimizations against ISA-checked images."""
import hashlib,json,struct,subprocess
from tools.experiments import game_record_display_list_renderer_151582c8_compile as r
from tools.experiments import game_record_display_list_renderer_151582c8_packet as target_packet
from tools.tests import game_record_display_list_renderer_151582c8_guest as g
DECL='typedef struct {\n    f32 x, y, z;\n} RecordPosition151582C8;\ntypedef struct\n#ifdef __GNUC__\n__attribute__((__may_alias__))\n#endif\n{\n    u8 header[0x10];\n    u8 flags, retained11;\n    s8 updateCallback, matrixCallback;\n    s16 timer;\n    u8 displayList, retained17;\n    u32 textureFlags, renderFlags0, renderFlags1, textureIndex;\n    u8 retained28[3], material;\n    u32 textureFlags0, textureFlags1;\n    s8 environmentMode, primitiveMode;\n    u8 retained36[2], directColor[4], inputColor[4];\n    u8 *lightingActor;\n    u8 lightingSlot, lightingMode, retained46[2];\n    RecordPosition151582C8 lightingPosition;\n    u8 retained54[4];\n    Mtx matrices[2];\n    u8 lightingDescriptor[0x24];\n} RenderRecord151582C8;\nextern s32 (*D_8008AE0C[])(Mtx *, void *);\nextern Gfx *D_8008AFB8[];\nextern u32 D_800A4AC8[];\nextern u8 D_800BE9C0;\nGfx *func_15142B7C(Gfx *, u32, u32);\nvoid func_151441A4(s16 *, s16 *, s16 *, s16 *,\n    u8, u8, u8, u8, u8, u8, u8, u8, u8, s32);\nvoid func_151442FC(s16 *, s16 *, s16 *, s16 *,\n    u8, u8, u8, u8, u8, u8, u8, u8, u8, s32);\nGfx *func_15142C10(Gfx *, s32, s32, s32, s32, u8 *);\nGfx *func_15142CF0(Gfx *, s32, s32, s32, s32, s32, s32, u8 *);\nGfx *func_1513F4E4(Gfx *, u8, u8 *);\nGfx *func_15142FBC(Gfx *, u32, u32, u8 *);\nGfx *func_151462C8(Gfx *, void *, u8, u8 *, u8, s16,\n    RecordPosition151582C8 *, u8, s32);\n\n'
from tools.tests import game_registered_model_renderer_15157420_native as previous
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
RUNTIME=r'''
typedef struct {u32 target,count,args[14],mask,values[10];} Call;
typedef struct {
 u32 view,accepted,mutation,seed,returned,count,page,wantedPage,home;
 Call calls[10];
 u8 initialOwner[512],wantedOwner[512],initialOutput[1024],wantedOutput[1024];
 u8 initialTable[2048],wantedTable[2048],initialLists[24],wantedLists[24];
} Row;
extern const Row rows[ROW_COUNT];
typedef char ABI[(sizeof(void*)==4&&sizeof(Row)==8332&&sizeof(Call)==108&&sizeof(RenderRecord151582C8)==252&&__builtin_offsetof(RenderRecord151582C8,matrices)==88&&__builtin_offsetof(RenderRecord151582C8,lightingDescriptor)==216)?1:-1];
static union {RenderRecord151582C8 value;u8 bytes[512];} objectStorage;
#define object objectStorage.value
static Gfx commands[128];static u8 actor[16];u32 D_800A4AC8[512];u8 D_800BE9C0;Gfx*D_8008AFB8[6];
static const Row*current;static u32 ordinal,error,initialized;static void*escaped[9];
static void copybytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 word(const void*p){u32 v;copybytes(&v,p,4);return v;}
static void putword(void*p,u32 v){copybytes(p,&v,4);}
static u32 address(const void*p){u32 a=(u32)p;u32 i;
 if(a>=(u32)&object&&a<(u32)&object+512)return 0x30000u+a-(u32)&object;
 if(a>=(u32)commands&&a<(u32)commands+1024)return 0x80000u+a-(u32)commands;
 if(a>=(u32)actor&&a<(u32)actor+16)return 0x71000u+a-(u32)actor;
 for(i=0;i<9;i++)if(escaped[i]&&p==escaped[i])return current->home-(i==0?21:i<5?6+(i-1)*2:14+(i-5)*2);
 return a;
}
static void record(u32 target,u32 n,const u32*a){u32 i,mask=0;const Call*c;
 if(ordinal>=current->count){error=1;return;}c=current->calls+ordinal;
 if(c->target!=target||c->count!=n)error=2;
 for(i=0;i<n;i++)if(c->args[i]!=a[i])error=3;
 for(i=0;i<9;i++)if(initialized&(1u<<i)){
  u32 v=i==0?*(u8*)escaped[i]:(u16)*(s16*)escaped[i];mask|=1u<<i;if(v!=c->values[i])error=4;
 }
 if(mask!=c->mask)error=5;ordinal++;
}
static void effect(u32 target,Gfx*out){u32 i;
 if(current->mutation&1)for(i=0;i<9;i++)if(escaped[i]){
  u32 value=i==0?(ordinal+current->seed)&1:((ordinal&1)?0x8000:0)+ordinal*37+current->seed;
  if(i==0)*(u8*)escaped[i]=(u8)value;else*(s16*)escaped[i]=(s16)value;initialized|=1u<<i;
 }
 if(current->mutation&2){
  object.flags^=6;object.material^=0x55;object.directColor[3]^=0x80;object.inputColor[3]^=0x40;
  object.displayList=(object.displayList+1)%6;object.textureIndex=(object.textureIndex+1)&255;
  D_800A4AC8[object.textureIndex*2+1]=0xA5000000u+ordinal;D_800BE9C0^=1;
 }
 if(target<0x15200000u&&target!=0x151441A4u&&target!=0x151442FCu){out->words.w0=0xA0000000u|ordinal;out->words.w1=0xB0000000u|(target&65535);}
}
'''
COLOR=previous.RUNTIME[previous.RUNTIME.index('static void colors'):previous.RUNTIME.index('Gfx *func_15142B7C')].replace('?2:6','?1:5')
HELPERS=previous.RUNTIME[previous.RUNTIME.index('Gfx *func_15142B7C'):previous.RUNTIME.index('Gfx *func_151462C8')]
SUFFIX=r'''
Gfx *func_151462C8(Gfx*p,void*d,u8 mode,u8*a,u8 slot,s16 view,RecordPosition151582C8*position,u8 flags,s32 extra){u32 v[9]={address(p),address(d),mode,address(a),slot,(u32)(s32)view,address(position),flags,(u32)extra};record(0x151462C8,9,v);effect(0x151462C8,p);return p+1;}
static s32 matrix(Mtx*p,void*o,u32 id){u32 v[2]={address(p),address(o)},i;record(0x15200000u+id*4,2,v);effect(0x15200000u+id*4,0);for(i=0;i<16;i++)putword((u8*)p+4*i,0xC0000000u+ordinal*0x100+i);return current->accepted;}
static s32 matrix0(Mtx*p,void*o){return matrix(p,o,0);}static s32 matrix1(Mtx*p,void*o){return matrix(p,o,1);}static s32 matrix2(Mtx*p,void*o){return matrix(p,o,2);}
s32(*D_8008AE0C[])(Mtx*,void*)={matrix0,matrix1,matrix2};
static int run(void){u32 n,i;Gfx*end;u8 packed[512];
 for(n=0;n<ROW_COUNT;n++){current=rows+n;
  copybytes(&object,current->initialOwner,512);copybytes(commands,current->initialOutput,1024);
  copybytes(D_800A4AC8,current->initialTable,2048);copybytes(D_8008AFB8,current->initialLists,24);
  object.lightingActor=actor;D_800BE9C0=current->page;ordinal=error=initialized=0;for(i=0;i<9;i++)escaped[i]=0;
  end=func_151582C8(commands,&object,(s16)current->view);
  if(error||ordinal!=current->count)return 21;if(address(end)!=current->returned)return 22;if(D_800BE9C0!=current->wantedPage)return 29;
  copybytes(packed,&object,512);putword(packed+64,address(object.lightingActor));
  for(i=0;i<512;i++)if(packed[i]!=current->wantedOwner[i])return 23;
  for(i=0;i<256;i++)if(address((void*)word((u8*)commands+i*4))!=word(current->wantedOutput+i*4))return 25;
  for(i=0;i<2048;i++)if(((u8*)D_800A4AC8)[i]!=current->wantedTable[i])return 26;
  for(i=0;i<24;i++)if(((u8*)D_8008AFB8)[i]!=current->wantedLists[i])return 27;
 }return 0;
}
'''
def row(c):
    assert not c.alias
    initial=g.fixture(c);wanted,calls,answer,snapshots=g.reference(initial,c);g.compare(c,[('original',g.truth())])
    block=bytearray(struct.pack('<9I',g.u32(c.view),c.accepted,c.mutation,c.seed,answer,len(calls),c.page,wanted[g.PAGE],g.STACK+c.phase))
    for i in range(10):
        target,args=calls[i]if i<len(calls)else(0,());values=[0]*10;mask=0
        if i<len(snapshots):
            for key,p,n,value in snapshots[i]:
                slot=0 if key=='sync'else 1+int(key[1])if key[0]=='e'else 5+int(key[1]);mask|=1<<slot;values[slot]=value
        block+=struct.pack('<27I',target,len(args),*args,*([0]*(14-len(args))),mask,*values)
    fields=[(20,2)]+[(i,4)for i in(24,28,32,36,44,48,64,72,76,80,*range(88,216,4))]
    for base,size,swaps in((g.OWNER,512,fields),(g.OUTPUT,1024,[(i,4)for i in range(0,1024,4)]),(g.TABLE,2048,[(i,4)for i in range(0,2048,4)]),(g.LISTS,24,[(i,4)for i in range(0,24,4)])):
        block+=previous.native(g.data(initial,base,size),swaps);block+=previous.native(g.data(wanted,base,size),swaps)
    assert len(block)==8332
    return block
def extract():
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();a=text.index('/* Apply the record\'s render state');b=text.index('\n}',a)+2
    return DECL+text[a:b]
def main():
    target_packet.prepare()
    cases=[c for c in g.corpus()if not c.alias];fixture=r.O/'replay-native-rows.bin';blob=b''.join(row(c)for c in cases);fixture.write_bytes(blob)
    asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
    selected=extract();variants=[('selected',selected)];results=[]
    for label,old,new in(('wrong-callback-rejection','== 0) {','== 2) {'),('wrong-color-source','record->inputColor[0]','record->inputColor[1]'),
        ('cached-environment','output = func_15142C10(output,','environmentR = 0; output = func_15142C10(output,'),
        ('wrong-view','record->lightingSlot, view,','record->lightingSlot, view + 1,'),
        ('wrong-matrix-buffer','&record->matrices[D_800BE9C0], G_MTX','&record->matrices[0], G_MTX'),
        ('wrong-display-list','D_8008AFB8[record->displayList]','D_8008AFB8[0]')):
        assert old in selected;variants.append((label,selected.replace(old,new)))
    for label,body in variants:
        for opt in(('-O0','-O2','-O3')if label=='selected'else('-O2',)):
            src=r.O/('replay-native-'+label+opt+'.c');exe=src.with_suffix('');src.write_text('#include <ultra64.h>\n'+body+'\n#define ROW_COUNT '+str(len(cases))+'\n'+RUNTIME+COLOR+HELPERS+SUFFIX+START.replace('void _start(void)','__attribute__((force_align_arg_pointer)) void _start(void)'))
            q=subprocess.run(native_command(opt,True)+['-Wno-unused-variable','-fstrict-aliasing','-fno-inline',str(src),str(asm),'-o',str(exe)],cwd=r.R,capture_output=True,text=True)
            (r.O/('replay-native-'+label+opt+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
            q=subprocess.run([str(exe)],cwd=r.R,capture_output=True);assert not(q.stdout or q.stderr),(label,opt,q.stdout,q.stderr)
            assert(q.returncode==0)==(label=='selected'),(label,opt,q.returncode)
            results.append(dict(variant=label,optimization=opt,exit=q.returncode))
    report=dict(function=r.FN,cases=len(cases),executions=len(cases)*3,effective_C_controls=len(variants)-1,
        actual_selected_C_extracted=True,SDK32_UBSan_strict_aliasing_no_inline=True,full_object_output_table_and_lists_checked=True,
        initialized_escaped_output_snapshots_checked=True,all_rows_original_ISA_checked=True,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
