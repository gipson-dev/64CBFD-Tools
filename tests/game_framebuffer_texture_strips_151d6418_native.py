"""Native32 SDK commands and cursor, with disjoint typed output and scalar globals."""
import json,struct
from tools.experiments import game_framebuffer_texture_strips_151d6418_match as p
from tools.tests.test_game_projected_packet_draw import native_command
def body():
 text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]
BASE='#include <ultra64.h>\nextern s32 D_800BE620,D_800BE624;\nGfx *func_151D6418(Gfx*,u32,u32,u32) __attribute__((noinline));\n'
HARNESS=r'''
s32 D_800BE620,D_800BE624;
static Gfx output[512] __attribute__((aligned(8)));static u32 wanted[1024];static u32 position;
static void quit(u32 status){__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
static void emit(u32 a,u32 b){wanted[position++]=a;wanted[position++]=b;}
static void check(u32 width,u32 height,u32 texture,u32 crop,u32 alpha,u32 typed){
 u32 i,y,stride=width*8u,line=(((width*2u+7u)>>3)&511u),size=(((width-1u)*4u)&4095u)*4096u+12u;
 u32 right=0xe4000000u|(((width-crop)*4u&4095u)*4096u),lrs=width*4u-1u,denom=(width*2u)>>3,dxt;
 Gfx *result;Gfx *(*volatile call)(Gfx*,u32,u32,u32)=func_151D6418;
 if(lrs>2047u)lrs=2047u;if(denom==0)denom=1;dxt=((denom+2047u)/denom)&4095u;
 for(i=0;i<512;i++){output[i].words.w0=0xa5a50000u+i;output[i].words.w1=0x5a5a0000u+i;wanted[2*i]=output[i].words.w0;wanted[2*i+1]=output[i].words.w1;}
 D_800BE620=(s32)width;D_800BE624=(s32)height;position=0;
 emit(0xfa000000u,0xffffff00u|(alpha&255u));emit(0xfc11fe23u,0xfffff7fbu);emit(0xef000cffu,0x00504340u);emit(0xd9000000u,0);emit(0xd7000002u,0xffffffffu);
 for(y=0;y<height;y+=4){
  emit(0xfd100000u,texture+0x80000000u);emit(0xf5100000u,0x07000000u);emit(0xe6000000u,0);emit(0xf3000000u,0x07000000u|(lrs*4096u)|dxt);emit(0xe7000000u,0);
  emit(0xf5100000u|(line*512u),0);emit(0xf2000000u,size);emit(right|((y+4u)*4u&4095u),y*4u&4095u);emit(0xe1000000u,0);emit(0xf1000000u,0x04000400u);emit(0xe7000000u,0);texture+=stride;
 }
 /* Restore the original input address after constructing the independent model. */
 texture-=((height+3u)/4u)*stride;
 result=typed?call(output,texture,crop,alpha):func_151D6418(output,texture,crop,alpha);
 if(result!=output+position/2u)quit(1);
 for(i=0;i<512;i++)if(output[i].words.w0!=wanted[2*i]||output[i].words.w1!=wanted[2*i+1])quit(2);
 if((u32)D_800BE620!=width||(u32)D_800BE624!=height)quit(3);
}
void _start(void){
 static const u32 widths[]={0,1,3,4,7,8,511,512,1023,0x3fffffffu,0x40000000u,0x7fffffffu,0x80000000u,0xffffffffu};
 static const u32 heights[]={0,1,4,5,8,9},textures[]={0,0x7fffffffu,0x80000000u,0xffffffffu},crops[]={0,1,7,0xffffffffu},alphas[]={0,1,127,255,0x12345678u,0xffffffffu};
 u32 t,w,h,tex,crop,alpha,count=0;
 if(sizeof(void*)!=4||sizeof(Gfx)!=8||sizeof(u32)!=4||sizeof(s32)!=4||((u32)&output[0]&7))quit(9);
 for(t=0;t<2;t++){
 for(w=0;w<14;w++)for(h=0;h<6;h++)for(tex=0;tex<4;tex++)for(crop=0;crop<4;crop++)for(alpha=0;alpha<6;alpha++){check(widths[w],heights[h],textures[tex],crops[crop],alphas[alpha],t);count++;}
 for(w=0;w<258;w++)for(alpha=0;alpha<6;alpha++){check(w,5,0xffff8000u,w^7u,alphas[alpha],t);count++;}
 }
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(&count),"d"(4):"memory");quit(0);
}
'''
def main():
 selected=body();pins=['sizeof(void*)==4','sizeof(u8)==1','sizeof(u16)==2','sizeof(s32)==4','sizeof(u32)==4','sizeof(Gfx)==8','(u32)&((Gfx*)0)->words.w0==0','(u32)&((Gfx*)0)->words.w1==4','G_TX_RENDERTILE==0','G_TX_LOADTILE==7','G_TX_LDBLK_MAX_TXL==2047','G_TEXTURE_IMAGE_FRAC==2','G_IM_SIZ_16b_BYTES==2','(G_RM_XLU_SURF|G_RM_XLU_SURF2|CVG_DST_SAVE)==0x00504340u','(G_TC_FILT|G_CD_DISABLE|G_AD_DISABLE|(15u<<G_MDSFT_BLENDMASK))==0x00000cffu','(s32)0x80000000u<0']
 sdk=BASE.replace(' __attribute__((noinline))','')+'Gfx*(*checked)(Gfx*,u32,u32,u32)=func_151D6418;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+pin+')?1:0):break;}\n' for pin in pins)+'}\n';recipe=json.loads((p.O/'actual-before-commands.json').read_bytes());ido=next(row for row in recipe if row[0]=='../ido/ido5.3_recomp/cc');ido=ido[:ido.index('-o')];results=[]
 for compiler,command,cwd in [('ido',ido,p.C),('native',native_command('-O2')+['-c'],p.R)]:
  for bad in (False,True):
   label='sdk-'+compiler+('-bad-layout' if bad else '');path=p.O/(label+'.c');path.write_bytes((sdk.replace('sizeof(Gfx)==8','sizeof(Gfx)==16') if bad else sdk).encode());r=p.subprocess.run(command+['-o',str(path.with_suffix('.o').relative_to(cwd)),str(path.relative_to(cwd))],cwd=cwd,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode!=0 if bad else r.returncode==0 and not r.stderr,(label,r.stderr[-2500:]);results.append(dict(compiler=compiler,bad_layout=bad,exit=r.returncode))
 controls={'texture_alpha':selected.replace('G_CC_MODULATEI_PRIM','G_CC_MODULATEIA_PRIM'),'coverage':selected.replace(' | CVG_DST_SAVE',''),'stride':selected.replace('texture_stride = width << 3','texture_stride = width << 2'),'crop':selected.replace('(width - crop) << 2','(width + crop) << 2'),'return':selected.replace('return gfx;','return gfx + 1;'),'alpha':selected.replace('255, 255, 255, alpha','255, 255, 255, 0')}
 runs=[];expected=(14*6*4*4*6+258*6)*2
 for name,source,opt,wanted in [('positive-'+opt[1:],selected,opt,0) for opt in ('-O0','-O2','-O3')]+[('positive-lto',selected,'-O2',0)]+[(name,source,'-O2',None) for name,source in controls.items()]:
  path=p.O/('native-'+name+'.c');path.write_bytes((BASE+source+'\n'+HARNESS).encode());exe=path.with_suffix('.elf');command=native_command(opt)+(['-flto'] if name=='positive-lto' else []);r=p.subprocess.run(command+[str(path.relative_to(p.R)),'-o',str(exe.relative_to(p.R))],cwd=p.R,capture_output=True,text=True);(p.O/('native-'+name+'-compile.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode==0 and not r.stderr,(name,r.stderr[-2500:]);r=p.subprocess.run([str(exe)],capture_output=True)
  if wanted==0:assert r.returncode==0 and struct.unpack('<I',r.stdout)[0]==expected,(name,r.returncode,r.stdout);count=expected
  else:assert r.returncode in (1,2,3) and not r.stdout,(name,r.returncode);count=0
  runs.append(dict(name=name,cases=count,exit=r.returncode));print(json.dumps(runs[-1]),flush=True)
 out=dict(function=p.FN,SDK_pins=len(pins),SDK_results=results,raw_byte_exact=True,guard_rows=0,typed_direct_and_function_pointer_calls=True,full512_Gfx_output_canaries_and_cursor_checked=True,texture_address_is_integer_and_not_dereferenced=True,native_width_and_address_words='all32bit pattern families; explicit modulo32 address arithmetic',native_height_domain='0,1,4,5,8,9; finite backed output',native_globals_and_output_disjoint=True,aliases_and_fault_states_guest_only=True,positive_profiles=4,cases_per_profile=expected,native_executions=4*expected,negative_runtime_controls=len(controls),runs=runs,source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
