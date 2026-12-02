"""Compile actual SDK32 C at three optimizations against ISA-checked images."""
import hashlib,json,struct,subprocess
from tools.experiments import game_timed_packet_renderer_1515bbf0_compile as r
from tools.experiments import game_timed_packet_renderer_1515bbf0_packet as target_packet
from tools.tests import game_timed_packet_renderer_1515bbf0_guest as g
DECL='typedef struct\n#ifdef __GNUC__\n__attribute__((__may_alias__))\n#endif\n{\n    u8 header[0x10];\n    u8 texture, flags, command, retained13;\n    s16 timer;\n    u8 retained16[2];\n    s32 packedTexture;\n    u32 retained1C;\n    u8 inputColor[4], directColor[4];\n    u8 colorScale, environmentMode, primitiveMode, renderMode, material;\n    u8 retained2D[3];\n    u32 renderFlags0, renderFlags1;\n    u8 retained38[0x18];\n    Vtx vertices[4];\n} PacketRenderRecord1515BBF0;\nextern u8 D_80090B60[][12];\nextern u32 D_800A4AC8[], D_800D2C9C;\nvoid func_151441A4(s16 *, s16 *, s16 *, s16 *,\n    u8, u8, u8, u8, u8, u8, u8, u8, u8, u8);\nvoid func_151442FC(s16 *, s16 *, s16 *, s16 *,\n    u8, u8, u8, u8, u8, u8, u8, u8, u8, u8);\nGfx *func_15142B7C(Gfx *, u32, u32);\nGfx *func_15142C10(Gfx *, s32, s32, s32, s32, u8 *);\nGfx *func_15142CF0(Gfx *, s32, s32, s32, s32, s32, s32, u8 *);\nGfx *func_15142E24(Gfx *, void *, s32, s32, s32, s32, s32, u8, void *, u8 *, s32);\nGfx *func_1513F4E4(Gfx *, u8, u8 *);\nGfx *func_15142FBC(Gfx *, u32, u32, u8 *);\n\n'
from tools.tests import game_registered_model_renderer_15157420_native as previous
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
RUNTIME=r'''
typedef struct {u32 target,count,args[14],mask,values[10];} Call;
typedef struct {
 u32 view,accepted,mutation,seed,returned,count,page,wantedPage,home;
 Call calls[10];
 u8 initialOwner[512],wantedOwner[512],initialOutput[1024],wantedOutput[1024];
 u8 initialTable[2048],wantedTable[2048],initialFlags[4],wantedFlags[4];
} Row;
extern const Row rows[ROW_COUNT];
typedef char ABI[(sizeof(void*)==4&&sizeof(Row)==8292&&sizeof(Call)==108&&sizeof(PacketRenderRecord1515BBF0)==144&&__builtin_offsetof(PacketRenderRecord1515BBF0,vertices)==80)?1:-1];
static union {PacketRenderRecord1515BBF0 value;u8 bytes[512];} objectStorage;
#define object objectStorage.value
static Gfx commands[128];u32 D_800A4AC8[512],D_800D2C9C;u8 D_80090B60[256][12];
static const Row*current;static u32 ordinal,error,initialized;static void*escaped[9];
static void copybytes(void*d,const void*s,u32 n){u8*a=d;const u8*b=s;u32 i;for(i=0;i<n;i++)a[i]=b[i];}
static u32 word(const void*p){u32 v;copybytes(&v,p,4);return v;}
static u32 address(const void*p){u32 a=(u32)p;u32 i;
 if(a>=(u32)&object&&a<(u32)&object+512)return 0x30000u+a-(u32)&object;
 if(a>=(u32)commands&&a<(u32)commands+1024)return 0x80000u+a-(u32)commands;
 if(a>=(u32)D_80090B60&&a<(u32)D_80090B60+3072)return 0x80090B60u+a-(u32)D_80090B60;
 for(i=0;i<9;i++)if(escaped[i]&&p==escaped[i])return current->home-(i==0?5:i<5?8+(i-1)*2:16+(i-5)*2);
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
  object.flags^=2;object.material^=0x55;object.inputColor[3]^=0x80;object.directColor[3]^=0x40;
  object.texture=(object.texture+1)&255;object.colorScale^=255;
  object.environmentMode=(object.environmentMode+1)&255;object.primitiveMode=(object.primitiveMode+3)&255;
  object.renderMode=(object.renderMode+1)&255;D_800A4AC8[object.renderMode*2+1]=0xA5000000u+ordinal;
  D_800D2C9C^=0x00210040;

 }
 if(target<0x15200000u&&target!=0x151441A4u&&target!=0x151442FCu){out->words.w0=0xA0000000u|ordinal;out->words.w1=0xB0000000u|(target&65535);}
}
'''
COLOR=previous.RUNTIME[previous.RUNTIME.index('static void colors'):previous.RUNTIME.index('Gfx *func_15142B7C')].replace('?2:6','?1:5').replace('u8 scale,s32 mode','u8 scale,u8 mode')
HELPERS=previous.RUNTIME[previous.RUNTIME.index('Gfx *func_15142B7C'):previous.RUNTIME.index('Gfx *func_151462C8')]
SUFFIX='\nGfx *func_15142E24(Gfx*p,void*d,s32 packed,s32 width,s32 height,s32 value,s32 index,u8 kind,void*attachment,u8*sync,s32 flags){u32 v[11];escaped[0]=sync;initialized|=1;v[0]=address(p);v[1]=address(d);v[2]=packed;v[3]=width;v[4]=height;v[5]=value;v[6]=index;v[7]=kind;v[8]=address(attachment);v[9]=address(sync);v[10]=flags;record(0x15142E24,11,v);effect(0x15142E24,p);return p+1;}\nstatic int run(void){u32 n,i;Gfx*end;\n for(n=0;n<ROW_COUNT;n++){current=rows+n;\n  copybytes(&object,current->initialOwner,512);copybytes(commands,current->initialOutput,1024);\n  copybytes(D_800A4AC8,current->initialTable,2048);copybytes(&D_800D2C9C,current->initialFlags,4);\n  ordinal=error=initialized=0;for(i=0;i<9;i++)escaped[i]=0;\n  end=func_1515BBF0(commands,&object,(s16)current->view);\n  if(error||ordinal!=current->count)return 21;if(address(end)!=current->returned)return 22;\n  for(i=0;i<512;i++)if(((u8*)&object)[i]!=current->wantedOwner[i])return 23;\n  for(i=0;i<256;i++)if(address((void*)word((u8*)commands+i*4))!=word(current->wantedOutput+i*4))return 25;\n  for(i=0;i<2048;i++)if(((u8*)D_800A4AC8)[i]!=current->wantedTable[i])return 26;\n  for(i=0;i<4;i++)if(((u8*)&D_800D2C9C)[i]!=current->wantedFlags[i])return 27;\n }return 0;\n}\n'
def row(c):
    assert not c.alias
    initial=g.fixture(c);wanted,calls,answer,snapshots=g.reference(initial,c);g.compare(c,[('original',g.truth())])
    block=bytearray(struct.pack('<9I',g.u32(c.view),0,c.mutation,c.seed,answer,len(calls),0,0,g.STACK+c.phase))
    for i in range(10):
        target,args=calls[i]if i<len(calls)else(0,());values=[0]*10;mask=0
        if i<len(snapshots):
            for key,p,n,value in snapshots[i]:
                slot=0 if key=='sync'else 1+int(key[1])if key[0]=='e'else 5+int(key[1]);mask|=1<<slot;values[slot]=value
        block+=struct.pack('<27I',target,len(args),*args,*([0]*(14-len(args))),mask,*values)
    fields=[(20,2)]+[(i,4)for i in(24,28,48,52,*range(80,144,4))]
    for base,size,swaps in((g.OWNER,512,fields),(g.OUTPUT,1024,[(i,4)for i in range(0,1024,4)]),(g.TABLE,2048,[(i,4)for i in range(0,2048,4)]),(g.GLOBAL,4,[(0,4)])):
        block+=previous.native(g.data(initial,base,size),swaps);block+=previous.native(g.data(wanted,base,size),swaps)
    assert len(block)==8292
    return block
def extract():
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();a=text.index('/* Apply the packet\'s colors');b=text.index('\n}',a)+2
    return DECL+text[a:b]
def main():
    target_packet.prepare()
    cases=[c for c in g.corpus()if not c.alias];fixture=r.O/'replay-native-rows.bin';blob=b''.join(row(c)for c in cases);fixture.write_bytes(blob)
    asm=r.O/'replay-native-rows.S';asm.write_text('.section .rodata\n.balign 4\n.global rows\nrows:\n.incbin "'+fixture.relative_to(r.R).as_posix()+'"\n.section .note.GNU-stack,"",@progbits\n')
    selected=extract();variants=[('selected',selected)];results=[]
    for label,old,new in(('wrong-color-input','record->inputColor[0]','record->inputColor[1]'),
        ('wrong-scale','record->colorScale,','0,'),
        ('cached-environment','output = func_15142C10(output,','environmentR = 0; output = func_15142C10(output,'),
        ('wrong-texture-source','D_80090B60[record->texture]','D_80090B60[0]'),
        ('wrong-vertex-base','gSPVertex(output, record->vertices,','gSPVertex(output, record->vertices + 1,'),
        ('wrong-triangle','output + 2, 0, 2, 3, 0','output + 2, 0, 1, 3, 0')):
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
        actual_selected_C_extracted=True,SDK32_UBSan_strict_aliasing_no_inline=True,full_object_output_table_and_global_flags_checked=True,
        initialized_escaped_output_snapshots_checked=True,all_rows_original_ISA_checked=True,results=results,fixture_SHA256=hashlib.sha256(blob).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
