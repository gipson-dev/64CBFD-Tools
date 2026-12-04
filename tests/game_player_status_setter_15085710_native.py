"""Typed native32 SDK fixture, independent field labels and real record members."""
import json,struct
from tools.experiments import game_player_status_setter_15085710_match as p
from tools.tests.test_game_projected_packet_draw import native_command

def parts():
 text=(p.O/'selected-source.c').read_text();start=text.index('/* The six field labels');a,b=p.function_span(text,p.FN)
 return text[start:a],text[a:b]

HARNESS=r'''
StatusRecordB21B0 D_800D2138[255];
StatusWordB21B0 D_800D213C[255],D_800D2140[255],D_800D2148[255];
StatusSignedByteB21B0 D_800D2144[255],D_800D2145[255];StatusUnsignedByteB21B0 D_800D2146[255];
s16 D_800D2340;u16 D_8008FDBC;u8 D_800BE616;s8 D_800E0C20;
static void quit(u32 status){__asm__ volatile("int $0x80"::"a"(1),"b"(status):"memory");__builtin_unreachable();}
static u8 prior[7][255*28],wanted[7][255*28];
static u8 *arrays[7]={(u8*)D_800D2138,(u8*)D_800D213C,(u8*)D_800D2140,(u8*)D_800D2144,(u8*)D_800D2145,(u8*)D_800D2146,(u8*)D_800D2148};
static const u32 patterns[]={0,99,127,0x80000080u,0x7fffffffu,0xffffffffu};
static const u32 values[]={0,1,100,127,128,255,0x80000000u,0xffffffffu};
static s32 signed8(u32 v){v&=255u;return v>=128u?(s32)v-256:(s32)v;}
static void check(s16 slot,s16 field,u32 old,u32 value,u32 flags,u32 typed){
 u32 a,i,base=(u32)slot*28u;u8 *at=0;u32 width=1,v=value;void(*volatile call)(s16,s16,s32)=func_15085710;
 /* All alias views are disjoint typed arrays in native C. Coherent physical
    aliases, negative slots and incoming-home aliases are covered in guest RAM. */
 for(a=0;a<7;a++)for(i=0;i<255*28;i++)arrays[a][i]=(u8)(i*29u+a*17u+0xa5u);
 D_8008FDBC=(u16)flags;D_800BE616=(u8)(flags>>1);D_800E0C20=(s8)(flags&1);
 if(slot<255){D_800D2138[slot].fields.wordC=(s32)old;D_800D2138[slot].fields.byte8=(s8)old;D_800D2138[slot].fields.byte9=(s8)old;}
 for(a=0;a<7;a++)for(i=0;i<255*28;i++)prior[a][i]=wanted[a][i]=arrays[a][i];
 if(slot<255){
  if(field==0||field==1||field==9){at=wanted[field==0?1:field==1?2:6]+base;width=4;}
  else if(field==2||field==5||field==8){at=wanted[field==2?3:field==5?4:5]+base;if(field==2&&(flags&1))v=6;}
  else if(field==3||field==4||field==6||field==7){
   if(field!=4||!(flags&1)){at=wanted[0]+base+(field==3||field==4?12:13);v=(u32)signed8((u32)signed8(old)+(field==3||field==6?value:0u-value));if(field==3&&(s32)v>100)v=100;if(field==6&&(s32)v>99)v=99;if(field==7&&(s32)v<0)v=0;}
  }else if(field==10){if(!(flags>>1)||!(flags&1)){at=wanted[0]+base+16;width=4;v=old+value;}}
  else if(field==11){at=wanted[0]+base+16;width=4;v=old-value;if(v&0x80000000u)v=0;}
 }
 if(at){if(width==1)*at=(u8)v;else{const u8 *bytes=(const u8*)&v;for(i=0;i<4;i++)at[i]=bytes[i];}}
 if(typed)call(slot,field,(s32)value);else func_15085710(slot,field,(s32)value);
 for(a=0;a<7;a++)for(i=0;i<255*28;i++)if(arrays[a][i]!=wanted[a][i])quit(1);
 if(D_8008FDBC!=(u16)flags||D_800BE616!=(u8)(flags>>1)||D_800E0C20!=(s8)(flags&1))quit(2);
}
void _start(void){u32 t,f,p,v,flags,s,b,count=0;static const s16 slots[]={0,1,254,255};
 if(sizeof(void*)!=4||sizeof(StatusRecordB21B0)!=28||sizeof(StatusFieldsB21B0)!=24||sizeof(StatusWordB21B0)!=28||sizeof(StatusSignedByteB21B0)!=28||sizeof(StatusUnsignedByteB21B0)!=28)quit(9);
 for(t=0;t<2;t++){
 for(f=0;f<12;f++)for(p=0;p<6;p++)for(v=0;v<8;v++)for(flags=0;flags<4;flags++)for(s=0;s<4;s++){check(slots[s],(s16)f,patterns[p],values[v],flags,t);count++;}
 for(b=0;b<256;b++)for(f=0;f<4;f++)for(v=0;v<8;v++){static const s16 fields[]={3,4,6,7};check(1,fields[f],b,values[v],0,t);count++;}
 for(f=0;f<4;f++){static const s16 invalid[]={-32768,-1,12,32767};check(0,invalid[f],0x80000000u,0xffffffffu,3,t);count++;}
 }
 __asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(&count),"d"(4):"memory");quit(0);
}
'''

def main():
 declarations,body=parts();base='#include <ultra64.h>\n'+declarations+'void func_15085710(s16,s16,s32) __attribute__((noinline));\n'
 pins=['sizeof(u8)==1','sizeof(s8)==1','sizeof(s16)==2','sizeof(s32)==4','sizeof(u32)==4','sizeof(void*)==4','sizeof(StatusFieldsB21B0)==24','sizeof(StatusRecordB21B0)==28','(u32)&((StatusRecordB21B0*)0)->fields==4','(u32)&((StatusFieldsB21B0*)0)->byte8==8','(u32)&((StatusFieldsB21B0*)0)->byte9==9','(u32)&((StatusFieldsB21B0*)0)->wordC==12','(s8)255==-1','(s32)0x80000000u<0']
 sdk=base.replace(' __attribute__((noinline))','')+'void(*checked)(s16,s16,s32)=func_15085710;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+pin+')?1:0):break;}\n' for pin in pins)+'}\n';results=[]
 recipe=json.loads((p.O/'actual-generated_B21B0-before-commands.json').read_bytes());ido=next(r for r in recipe if r[0]=='../ido/ido5.3_recomp/cc');ido=ido[:ido.index('-o')]
 for compiler,command,cwd in [('ido',ido,p.C),('native',native_command('-O2')+['-c'],p.R)]:
  for bad in (False,True):
   name='sdk-'+compiler+('-bad-width' if bad else '');path=p.O/(name+'.c');path.write_bytes((sdk.replace('sizeof(StatusRecordB21B0)==28','sizeof(StatusRecordB21B0)==32') if bad else sdk).encode());args=command+['-o',str(path.with_suffix('.o').relative_to(cwd)),str(path.relative_to(cwd))]
   r=p.subprocess.run(args,cwd=cwd,capture_output=True,text=True);(p.O/(name+'-compile.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode!=0 if bad else r.returncode==0 and not r.stderr,(name,r.stderr[-2000:]);results.append(dict(compiler=compiler,wrong_layout=bad,exit=r.returncode))
 controls={'health_clamp':body.replace('> 100 ? 100','> 99 ? 99'),'lives_clamp':body.replace('> 99 ? 99','> 98 ? 98'),'gate_or':body.replace('!D_800BE616 || !D_800E0C20','!D_800BE616 && !D_800E0C20'),'override':body.replace('value = 6','value = 7'),'decrement':body.replace('status->byte9 - (u32)value','status->byte9 + (u32)value'),'slot_boundary':body.replace('slot >= 255','slot >= 254')}
 runs=[];expected=(12*6*8*4*4+256*4*8+4)*2
 for name,changed,opt,wanted in [('positive-'+opt[1:],body,opt,0) for opt in ('-O0','-O2','-O3')]+[('positive-lto',body,'-O2',0)]+[(name,changed,'-O2',1) for name,changed in controls.items()]:
  path=p.O/('native-'+name+'.c');path.write_bytes((base+changed+'\n'+HARNESS).encode());command=native_command(opt)+(['-flto'] if name=='positive-lto' else []);exe=path.with_suffix('.elf');r=p.subprocess.run(command+[str(path.relative_to(p.R)),'-o',str(exe.relative_to(p.R))],cwd=p.R,capture_output=True,text=True);(p.O/('native-'+name+'-compile.log')).write_bytes((r.stdout+r.stderr).encode());assert r.returncode==0 and not r.stderr,(name,r.stderr[-2500:]);r=p.subprocess.run([str(exe)],capture_output=True);assert r.returncode==wanted,(name,r.returncode)
  count=struct.unpack('<I',r.stdout)[0] if not wanted else 0;assert count==expected if not wanted else not r.stdout;runs.append(dict(name=name,cases=count,exit=r.returncode));print(json.dumps(runs[-1]),flush=True)
 out=dict(function=p.FN,SDK_pins=len(pins),SDK_results=results,typed_direct_and_function_pointer_calls=True,native_record_slots='0..254; clipped 255; invalid selectors',native_alias_views_disjoint_typed_arrays=True,biased_updates_use_real_StatusRecord_fields=True,guest_only_physical_alias_and_negative_slots=True,all_object_representation_canaries_checked=True,positive_profiles=4,cases_per_profile=expected,native_executions=expected*4,negative_runtime_controls=len(controls),runs=runs,source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
