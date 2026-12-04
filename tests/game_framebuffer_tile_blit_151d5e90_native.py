"""Two-TU native32 SDK rendering, typed ABI, backed canaries and controls."""
import json,struct
from tools.experiments import game_framebuffer_tile_blit_151d5e90_match as p
from tools.tests.test_game_projected_packet_draw import native_command
BASE='#include <ultra64.h>\nextern s32 D_800BE620,D_800BE624;\nGfx *func_151D5E90(Gfx*,u32,u32,u32) __attribute__((noinline,noclone));\n'
HARNESS=r'''
s32 D_800BE620,D_800BE624;
static Gfx output[512] __attribute__((aligned(8)));static u32 wanted[1024],position;
static void quit(u32 status){__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
static void emit(u32 a,u32 b){wanted[position++]=a;wanted[position++]=b;}
static void check(u32 width,u32 height,u32 texture,u32 unused0,u32 unused1,u32 typed){
 u32 i,y=0,rows=16;Gfx *result;Gfx *(*volatile call)(Gfx*,u32,u32,u32)=func_151D5E90;
 for(i=0;i<512;i++){output[i].words.w0=0xa5a50000u+i;output[i].words.w1=0x5a5a0000u+i;wanted[2*i]=output[i].words.w0;wanted[2*i+1]=output[i].words.w1;}
 D_800BE620=(s32)width;D_800BE624=(s32)height;position=0;
 emit(0xe7000000u,0);emit(0xfcffffffu,0xfffcf279u);emit(0xef000cffu,0x0f0a4000u);emit(0xd9000000u,0);emit(0xd7000002u,0xffffffffu);
 while(y<height){
  u32 end=y+rows,x=0,columns=128;if(end>height){rows=height-y;end=y+rows;}
  while(x<width){
   u32 right=x+columns,line,left,last,top,bottom,lastrow;if(right>width){columns=width-x;right=x+columns;}
   line=((((right-1u-x)*2u+9u)>>3)&511u)*512u;left=(x*4u)&4095u;last=((right-1u)*4u)&4095u;top=(y*4u)&4095u;bottom=(end*4u)&4095u;lastrow=((end-1u)*4u)&4095u;
   emit(0xfd100000u|((width-1u)&4095u),texture);emit(0xf5100000u|line,0x07000000u);emit(0xe6000000u,0);
   emit(0xf4000000u|(left*4096u)|top,0x07000000u|(last*4096u)|lastrow);emit(0xe7000000u,0);emit(0xf5100000u|line,0);
   emit(0xf2000000u|(left*4096u)|top,(last*4096u)|lastrow);emit(0xe4000000u|(((right*4u)&4095u)*4096u)|bottom,(left*4096u)|top);
   emit(0xe1000000u,(x<<21)|((y*32u)&65535u));emit(0xf1000000u,0x04000400u);emit(0xe7000000u,0);x=right;
  }y=end;
 }emit(0xef080c3fu,0x0f0a4000u);
 result=typed?call(output,texture,unused0,unused1):func_151D5E90(output,texture,unused0,unused1);
 if(result!=output+position/2u)quit(1);for(i=0;i<512;i++)if(output[i].words.w0!=wanted[2*i]||output[i].words.w1!=wanted[2*i+1])quit(2);
 if((u32)D_800BE620!=width||(u32)D_800BE624!=height)quit(3);
}
void _start(void){
 static const u32 widths[]={0,1,2,127,128,129,255,256,257,511,512,513},heights[]={0,1,15,16,17,31,32,33},textures[]={0,0x7fffffffu,0x80000000u,0xffffffffu},unused[]={0,1,0x80000000u,0xffffffffu},huge[]={0x3fffffffu,0x40000000u,0x7fffffffu,0x80000000u,0xffffff80u,0xffffffffu};
 u32 t,w,h,tex,a,b,count=0;if(sizeof(void*)!=4||sizeof(Gfx)!=8||sizeof(u32)!=4||sizeof(s32)!=4||((u32)&output[0]&7))quit(9);
 for(t=0;t<2;t++)for(w=0;w<12;w++)for(h=0;h<8;h++)for(tex=0;tex<4;tex++)for(a=0;a<4;a++)for(b=0;b<4;b++){check(widths[w],heights[h],textures[tex],unused[a],unused[b],t);count++;}
 for(t=0;t<2;t++)for(w=0;w<6;w++)for(tex=0;tex<4;tex++)for(a=0;a<4;a++)for(b=0;b<4;b++){check(huge[w],0,textures[tex],unused[a],unused[b],t);count++;}
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(&count),"d"(4):"memory");quit(0);
}
'''
def body():
 text=(p.O/'selected-source.c').read_text();a,b=p.function_span(text,p.FN);return text[a:b]
def main():
 selected=body();pins=['sizeof(void*)==4','sizeof(u8)==1','sizeof(u16)==2','sizeof(s32)==4','sizeof(u32)==4','sizeof(Gfx)==8','(u32)&((Gfx*)0)->words.w0==0','(u32)&((Gfx*)0)->words.w1==4','G_TX_RENDERTILE==0','G_TX_LOADTILE==7','G_TEXTURE_IMAGE_FRAC==2','G_IM_SIZ_16b_TILE_BYTES==2','G_IM_SIZ_16b_LINE_BYTES==2','(G_RM_PASS|GBL_c2(G_BL_CLR_IN,G_BL_0,G_BL_CLR_IN,G_BL_1)|FORCE_BL)==0x0f0a4000u','(G_TC_FILT|G_CD_DISABLE|G_AD_DISABLE|(15u<<G_MDSFT_BLENDMASK))==0x00000cffu','(G_TP_PERSP|G_TC_FILT|G_CD_MAGICSQ|G_AD_DISABLE|(15u<<G_MDSFT_BLENDMASK))==0x00080c3fu','(s32)0x80000000u<0']
 sdk=BASE.replace(' __attribute__((noinline,noclone))','')+'Gfx*(*checked)(Gfx*,u32,u32,u32)=func_151D5E90;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+pin+')?1:0):break;}\n' for pin in pins)+'}\n'
 recipe=json.loads((p.O/'actual-target-before-commands.json').read_bytes());ido=next(row for row in recipe if row[0]=='../ido/ido5.3_recomp/cc');ido=ido[:ido.index('-o')];results=[]
 for compiler,command,cwd in [('ido',ido,p.C),('native',native_command('-O2')+['-c'],p.R)]:
  for bad in (False,True):
   label='sdk-'+compiler+('-bad-layout' if bad else '');path=p.O/(label+'.c');path.write_bytes((sdk.replace('sizeof(Gfx)==8','sizeof(Gfx)==16') if bad else sdk).encode());r=p.subprocess.run(command+['-o',str(path.with_suffix('.o').relative_to(cwd)),str(path.relative_to(cwd))],cwd=cwd,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode!=0 if bad else r.returncode==0 and not r.stderr,(label,r.stderr[-2000:]);results.append(dict(compiler=compiler,bad_layout=bad,exit=r.returncode))
 controls={'tile_width':selected.replace('columns = 128','columns = 64'),'tile_height':selected.replace('rows = 16','rows = 8'),'texture':selected.replace('gDPLoadTextureTile(gfx++, texture_address,','gDPLoadTextureTile(gfx++, texture_address + 8u,'),'blender':selected.replace(' | FORCE_BL',''),'return':selected.replace('return gfx;','return gfx + 1;'),'ignored_word':selected.replace('columns = 128','columns = 128 + (unused0 & 1)')}
 assert all(v!=selected for v in controls.values());expected=13056;runs=[]
 for name,source,opt,wanted in [('positive-'+opt[1:],selected,opt,0) for opt in ('-O0','-O2','-O3')]+[('positive-lto',selected,'-O2',0)]+[(name,source,'-O2',None) for name,source in controls.items()]:
  target=p.O/('native-'+name+'-target.c');driver=p.O/('native-'+name+'-driver.c');target.write_bytes((BASE+source+'\n').encode());driver.write_bytes((BASE+HARNESS).encode());exe=p.O/('native-'+name+'.elf');command=native_command(opt)+(['-flto'] if name=='positive-lto' else []);r=p.subprocess.run(command+[str(target.relative_to(p.R)),str(driver.relative_to(p.R)),'-o',str(exe.relative_to(p.R))],cwd=p.R,capture_output=True,text=True);(p.O/('native-'+name+'-compile.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode==0 and not r.stderr,(name,r.stderr[-2000:]);r=p.subprocess.run([str(exe)],capture_output=True)
  if wanted==0:assert r.returncode==0 and struct.unpack('<I',r.stdout)[0]==expected,(name,r.returncode,r.stdout);count=expected
  else:assert r.returncode in (1,2,3) and not r.stdout,(name,r.returncode);count=0
  runs.append(dict(name=name,cases=count,exit=r.returncode));print(json.dumps(runs[-1]),flush=True)
 prototype='Gfx *func_151D5E90(Gfx *commands, u32 texture_address, u32 unused0, u32 unused1);';assert prototype in (p.O/'selected-caller-source.c').read_text()
 out=dict(function=p.FN,SDK_pins=len(pins),SDK_results=results,raw_byte_exact=False,guard_rows=2,typed_direct_and_function_pointer_calls=True,separate_target_and_driver_TUs=True,all_profiles_and_LTO_cross_TU=True,full512_Gfx_output_canaries_and_cursor_checked=True,texture_address_integer_not_CPU_dereferenced=True,both_ignored_words_varied_independently=True,caller_prototype_repaired_and_identical=True,full_return_domain='width0..513/heights0..33 tile boundaries; six huge width families only at height0',native_globals_and_output_disjoint=True,aliases_faults_and_wrapping_loops_guest_only_or_unexecuted=True,positive_profiles=4,cases_per_profile=expected,native_executions=4*expected,negative_runtime_controls=len(controls),runs=runs,source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
