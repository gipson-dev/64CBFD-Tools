from tools.experiments import game_matrix_effect_150c8730_packet as target_packet
"""SDK32 actual source with allocated typed records and opaque provider contracts."""
import json,subprocess
from tools.tests import game_matrix_effect_150c8730_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
O=g.O;R=g.R
def main():
    target_packet.prepare()
    root=O/'replay-native';root.mkdir(exist_ok=True)
    live=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else (O/'qualified-source.c').read_text();start=live.index('s32 func_150C8730(');body=live[start:live.index('\n}',start)+2]
    source=(O/'types.c').read_text()+'\n'+body.replace('func_150C8730(','subject(')
    rows=[]
    for c in g.cases():
        if c.rm or c.alias or c.private or c.gu:continue
        initial=g.fixture(c);mem,calls,ops,csr,result,snapshots=g.reference(initial,c)
        expect=[g.read(mem,g.EFFECT+i,n)for i,n in((0x14,4),(0x18,4),(0x1C,4),(0xB8,4),(0x40,4),(0xC4,4),(0x76,2),(0x7A,2))]
        vals=(c.kind,c.height,c.attached,c.page,c.mutation,len(calls),result,*g.values(c),*(snapshots[0]if snapshots else [0]*16),*expect,*(g.read(mem,g.CONSTANT+4*i)for i in range(4)))
        scalar=lambda xs:','.join('0x%xu'%v for v in xs)
        rows.append('{'+scalar(vals[:7])+','+','.join('{'+scalar(vals[a:z])+'}'for a,z in((7,16),(16,32),(32,40),(40,44)))+'}')
    text='''#include <ultra64.h>
#define OFF(T,F) __builtin_offsetof(T,F)
typedef union{u32 u;f32 f;} Bits;
SOURCE
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(Mtx)==64,"SDK32");
_Static_assert(OFF(MatrixContext150C8730,matrices)==0x34&&OFF(Actor150C8730,kind)==0x84&&OFF(Actor150C8730,attachment)==0x2D0,"input fields");
_Static_assert(OFF(MatrixEffect150C8730,rotationX)==0xB8&&OFF(MatrixEffect150C8730,rotationY)==0x40&&OFF(MatrixEffect150C8730,rotationZ)==0xC4&&OFF(MatrixEffect150C8730,angle76)==0x76&&OFF(MatrixEffect150C8730,angle7A)==0x7A,"output fields");
static struct Row{u32 kind,height,attached,page,mutation,calls,result,v[9],matrix[16],out[8],constants[4];}const rows[]={ROWS};
static struct Row const *current;static u32 calls,error;
static MatrixContext150C8730 context;static Actor150C8730 actor;static Attachment150C8730 attachment;static MatrixEffect150C8730 effect;static Mtx matrices[2];
u8 D_800BE9C0;f32 D_800A04F0,D_800A04F4,D_800A04F8,D_800A04FC;
static f32 fl(u32 u){Bits b;b.u=u;return b.f;}static u32 ub(f32 f){Bits b;b.f=f;return b.u;}
void guMtxL2F(f32 mf[4][4],Mtx *mt){u32 i,page=current->page?0:1;
 if(calls++!=0||mt!=matrices+page)error=1;
 for(i=0;i<16;i++)mf[i/4][i%4]=((s32)i-7)*(s32)(page+1)*.5f;
 if(current->mutation){D_800BE9C0=255-current->page;context.matrices=matrices+1;actor.kind=0;}}
void func_1503E5F8(f32 mat[4][4],f32*x,f32*y,f32*z,f32*rx,f32*ry,f32*rz,f32*sx,f32*sy,f32*sz){u32 i;f32*dest[9]={x,y,z,rx,ry,rz,sx,sy,sz};
 if(calls++!=1)error=1;for(i=0;i<16;i++)if(ub(mat[i/4][i%4])!=current->matrix[i])error=1;
 for(i=0;i<9;i++)*dest[i]=fl(current->v[i]);
 if(current->mutation){D_800A04F0=6.5f;D_800A04F4=7.25f;D_800A04F8=-8.5f;}}
MatrixEffect150C8730*func_15073118(Actor150C8730*a,s32 neg,s32 type,f32 a0,f32 a1,f32 a2,f32 a3,f32 a4,f32 a5,f32 a6,s32 lifetime){
 if(calls++!=2||a!=&actor||neg!=-1||type!=0x4E||ub(a0)||ub(a1)||ub(a2)||ub(a3)||ub(a4)!=current->constants[0]||ub(a5)!=current->constants[1]||ub(a6)!=current->constants[2]||lifetime!=200)error=1;return &effect;}
static int run(void){u32 i,j;for(i=0;i<sizeof(rows)/sizeof(rows[0]);i++){
 current=rows+i;calls=error=0;context.matrices=matrices;actor.kind=current->kind;attachment.height=fl(current->height);actor.attachment=current->attached?&attachment:0;D_800BE9C0=current->page;
 for(j=0;j<sizeof(effect);j++)((u8*)&effect)[j]=(j*29+90)&255;
 D_800A04F0=42.79999923706055f;D_800A04F4=49.900001525878906f;D_800A04F8=2.9000000953674316f;D_800A04FC=182.04444885253906f;
 if((u32)subject(&context,&actor)!=current->result||error||calls!=current->calls)return 1;
 if(current->result){u32 actual[8]={ub(effect.position[0]),ub(effect.position[1]),ub(effect.position[2]),ub(effect.rotationX),ub(effect.rotationY),ub(effect.rotationZ),(u16)effect.angle76,(u16)effect.angle7A};for(j=0;j<8;j++)if(actual[j]!=current->out[j])return 1;}
 }return 0;}
void __attribute__((force_align_arg_pointer)) _start(void){int status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status));__builtin_unreachable();}
'''.replace('SOURCE',source).replace('ROWS',',\n'.join(rows))
    def run(src,label,opt):
        path=root/(label+'.c');path.write_text(src);exe=root/label
        args=native_command(opt)+['-fno-inline','-fstrict-aliasing','-fsanitize=float-cast-overflow',str(path),'-o',str(exe)]
        p=subprocess.run(args,cwd=R,capture_output=True,text=True);(root/(label+'-compile.txt')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr[-3000:]
        return subprocess.run([str(exe)],capture_output=True,timeout=20)
    profiles={}
    for opt in('-O0','-O2','-O3'):
        p=run(text,'sdk32'+opt,opt);assert(p.returncode,p.stdout,p.stderr)==(0,b'',b''),(opt,p.returncode,p.stderr);profiles[opt]=len(rows)
    controls={'eligibility':source.replace('kind == 35','kind == 36'),'matrix-page':source.replace('(buffer == 0)','(buffer != 0)'),'effect-type':source.replace('effectType = 0x4E','effectType = 0x4F'),'position-output':source.replace('effect->position[0] = x','effect->position[0] = y'),'angle-bias':source.replace('90.0f','89.0f')}
    for label,bad in controls.items():
        assert bad!=source;p=run(text.replace(source,bad),'control-'+label,'-O2');assert p.returncode==1,(label,p.returncode,p.stderr)
    receipt=dict(cases=len(rows),executions=len(rows)*3,profiles=profiles,SDK32_typed_actual_C=True,UBSan_float_cast_strict_alias_no_inline=True,effective_controls=list(controls),opaque_three_provider_contracts=True,private_guest_aliases_excluded=True,hardware_FCSR_not_claimed=True,source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-native.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True);return receipt
if __name__=='__main__':main()
