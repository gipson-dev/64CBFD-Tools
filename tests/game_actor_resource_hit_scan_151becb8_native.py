"""SDK32 typed leaf and separate providers against full independent byte vectors."""
from pathlib import Path
import json,shutil,struct,subprocess,tempfile
from tools.tests import game_actor_resource_hit_scan_151becb8_execution as e
from tools.experiments import game_actor_resource_hit_scan_151becb8_match as p

REGIONS=((e.OWNER-16,0x170),(e.ACTORS,26*812),(e.MARK,16),(e.PAGE,1))
canonical=lambda m:bytes(m[a+i] for a,n in REGIONS for i in range(n))
PREFIX='#include <ultra64.h>\n#include "structs.h"\n'+'''typedef struct {
    u8 retained00[0x3B];u8 identity;u8 retained3C[0x2F0];
} MaskEffectOwner1E73B0;
extern MaskEffectOwner1E73B0 D_800CC2D0[];
'''+p.DECLS+'\ns32 func_151BECB8(u8 *);\n'

def harness():
    return PREFIX+r'''
#include "native_runtime.h"
extern s32 call_target(u8 *);
u32 N228_indirect;
MaskEffectOwner1E73B0 D_800CC2D0[26];
static struct {u8 pre[16];ResourceHitOwner151BECB8 value;u8 post[44];} storage;
static u32 marker[4];static u8 page;
enum {NBYTES=21497,MAXCALLS=208};
static u32 row[8],ordinal,index_actor,observed[MAXCALLS][16],output_count;
static f32 *outputs[8];
static u8 initial[NBYTES],expected[NBYTES],actual[NBYTES];
static const u32 guest[]={0x2fff0,0x800cc2d0,0x50000,0x50010};
static const u32 sizes[]={368,21112,16,1};
static u8 *const regions[]={(u8*)&storage,(u8*)D_800CC2D0,(u8*)marker,&page};
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(MaskEffectOwner1E73B0)==812,"SDK32 actor");
_Static_assert(sizeof(ResourceHitOwner151BECB8)==308&&sizeof(storage)==368,"owner size");
_Static_assert(__builtin_offsetof(ResourceHitOwner151BECB8,field01)==1&&__builtin_offsetof(ResourceHitOwner151BECB8,field0C)==12&&__builtin_offsetof(ResourceHitOwner151BECB8,flags)==16&&__builtin_offsetof(ResourceHitOwner151BECB8,mode)==72&&__builtin_offsetof(ResourceHitOwner151BECB8,position)==84&&__builtin_offsetof(ResourceHitOwner151BECB8,field60)==96&&__builtin_offsetof(ResourceHitOwner151BECB8,fieldFC)==252&&__builtin_offsetof(ResourceHitOwner151BECB8,field11B)==283&&__builtin_offsetof(ResourceHitOwner151BECB8,volume)==288,"owner offsets");
static u32 be(const u8*p){return(u32)p[0]<<24|(u32)p[1]<<16|(u32)p[2]<<8|p[3];}
static u32 be16(const u8*p){return(u32)p[0]<<8|p[1];}
static void big(u8*p,u32 v){unsigned i;for(i=0;i<4;i++)p[3-i]=v>>(8*i);}
static void big16(u8*p,u16 v){p[0]=v>>8;p[1]=v;}
static u32 get(const void*p){u32 v;memcpy(&v,p,4);return v;}
static void set(void*p,u32 v){memcpy(p,&v,4);}
static u16 half(const void*p){u16 v;memcpy(&v,p,2);return v;}
static void set16(void*p,u16 v){memcpy(p,&v,2);}
static u32 bits(f32 f){u32 v;memcpy(&v,&f,4);return v;}
static f32 floating(u32 v){f32 f;memcpy(&f,&v,4);return f;}
static u32 locate(const void*p){u32 value=(u32)p;unsigned i;for(i=0;i<4;i++)if(value>=(u32)regions[i]&&value-(u32)regions[i]<sizes[i])return guest[i]+value-(u32)regions[i];exit(44);}
static const u32 ownerfields[]={0x54,0x58,0x5c,0x60,0xfc,0x120,0x124,0x128,0x12c};
static const u32 actorfields[]={0,0x14,0x18,0x1c};
static const u32 actorhalves[]={0xd2,0xd4,0xd6};
static void decode(void){unsigned i,j,k,at=0;u8*a,*o=(u8*)&storage.value;
 for(i=0;i<4;i++){memcpy(regions[i],initial+at,sizes[i]);at+=sizes[i];}
 for(i=0;i<9;i++)set(o+ownerfields[i],be(o+ownerfields[i]));
 for(j=0;j<26;j++){a=(u8*)&D_800CC2D0[j];for(i=0;i<4;i++)set(a+actorfields[i],be(a+actorfields[i]));for(i=0;i<3;i++)set16(a+actorhalves[i],be16(a+actorhalves[i]));}
 for(k=0;k<4;k++)set(&marker[k],be((u8*)&marker[k]));
}
static void encode(void){unsigned i,j,at=0;u8*dst,*a;
 for(i=0;i<4;i++){memcpy(actual+at,regions[i],sizes[i]);at+=sizes[i];}
 for(i=0;i<9;i++)big(actual+16+ownerfields[i],get((u8*)&storage.value+ownerfields[i]));
 dst=actual+368;
 for(j=0;j<26;j++){a=(u8*)&D_800CC2D0[j];for(i=0;i<4;i++)big(dst+j*812+actorfields[i],get(a+actorfields[i]));for(i=0;i<3;i++)big16(dst+j*812+actorhalves[i],half(a+actorhalves[i]));}
 for(i=0;i<4;i++)big(actual+368+21112+i*4,marker[i]);
}
static u32 csr(void){u32 v;__asm__ volatile("stmxcsr %0":"=m"(v));return v;}
static void setcsr(u32 v){__asm__ volatile("ldmxcsr %0"::"m"(v):"memory");}
static u32 rm(u32 n){static const u32 map[]={0,3,2,1};return map[n&3];}
static void environment(void){if(row[0]&8){static const u32 inv[]={0,3,2,1};u32 v=csr(),r=(inv[(v>>13)&3]+ordinal)&3;setcsr((v&~0x6000u)|(rm(r)<<13));}}
static u32 calculate(u32 a,u32 b,u32 operation){u32 out;
 if(operation==32){s32 value=(s32)a;__asm__ volatile("cvtsi2ssl %1,%%xmm0\nmovd %%xmm0,%0":"=r"(out):"r"(value):"xmm0");return out;}
 switch(operation){
 case 0:__asm__ volatile("movd %1,%%xmm0\nmovd %2,%%xmm1\naddss %%xmm1,%%xmm0\nmovd %%xmm0,%0":"=r"(out):"r"(a),"r"(b):"xmm0","xmm1");break;
 case 2:__asm__ volatile("movd %1,%%xmm0\nmovd %2,%%xmm1\nmulss %%xmm1,%%xmm0\nmovd %%xmm0,%0":"=r"(out):"r"(a),"r"(b):"xmm0","xmm1");break;
 case 4:__asm__ volatile("movd %1,%%xmm0\nsqrtss %%xmm0,%%xmm0\nmovd %%xmm0,%0":"=r"(out):"r"(a):"xmm0");break;
 default:exit(46);
 }return out;
}
static void track(f32*p){unsigned i;if(!p)exit(43);for(i=0;i<output_count;i++)if(outputs[i]==p)return;if(output_count==8)exit(43);outputs[output_count++]=p;}
static u32*record(u32 target,const u32*args,unsigned n,const struct17*snap){unsigned i;u32*o;if(ordinal>=MAXCALLS||n>9)exit(43);o=observed[ordinal++];memset(o,0,64);o[0]=target;for(i=0;i<n;i++)o[i+1]=args[i];if(snap){o[10]=bits(snap->unk0);o[11]=bits(snap->unk4);o[12]=bits(snap->unk8);}o[13]=page;o[14]=(csr()>>13)&3;return o;}
static void effects(void){unsigned j,n=ordinal;ResourceHitOwner151BECB8*o=&storage.value;u8*a;
 if(row[0]&1){static const u32 offsets[]={0x54,0x58,0x5c,0x120,0x124,0x128,0x12c};for(j=0;j<7;j++)set((u8*)o+offsets[j],bits((f32)((s32)((n+j)%23)-11)));o->volume.tag=n*37;}
 if(row[0]&2){static const u8 modes[]={0,1,2,3,4,127,255};o->mode=modes[n%7];o->field01=n*71;o->field0C=n*53;o->field11B=n*19;o->flags^=0x10;set(&o->fieldFC,0x80000000u+n);o->field60=n*17;}
 if((row[0]&4)&&index_actor<25){a=(u8*)&D_800CC2D0[index_actor+1];set(a,1);a[4]=7;a[0x127]=(n*11)&127;}
 if(row[0]&8)for(j=0;j<output_count;j++)*outputs[j]=(f32)((n+j)%9);
}
s32 func_151BEE94(u8*a){u32 args[]={locate(a)};s32 result;index_actor=((u32)a-(u32)D_800CC2D0)/812;if(index_actor>=26)exit(43);record(0x151bee94,args,1,0);effects();result=a[0x127]!=255&&get(a)!=0&&a[4]!=255;environment();return result;}
void func_1515C1A0(struct127*actor,struct17*position,f32*radius,f32*height){u8*a=(u8*)actor;u32 args[]={locate(a),0,0,0};
 track(&position->unk0);track(&position->unk4);track(&position->unk8);track(radius);track(height);record(0x1515c1a0,args,4,0);effects();
 if(a[4]<187&&a[4]!=255){*radius=floating(calculate((s32)(s16)half(a+0xd2),0,32));*height=floating(calculate((s32)(s16)half(a+0xd4),0,32));position->unk0=floating(get(a+0x14));position->unk4=floating(calculate(get(a+0x18),calculate((s32)(s16)half(a+0xd6),0,32),0));position->unk8=floating(get(a+0x1c));}
 else{*radius=1.0f;*height=1.0f;position->unk0=floating(get(a+0x14));position->unk4=floating(get(a+0x18));position->unk8=floating(get(a+0x1c));}environment();
}
f32 func_15143E64(f32*vector){u32 args[]={0},x,y,z,result;struct17 snapshot;track(&vector[0]);track(&vector[1]);track(&vector[2]);snapshot.unk0=vector[0];snapshot.unk4=vector[1];snapshot.unk8=vector[2];record(0x15143e64,args,1,&snapshot);effects();
 x=calculate(bits(vector[0]),bits(vector[0]),2);y=calculate(bits(vector[1]),bits(vector[1]),2);z=calculate(bits(vector[2]),bits(vector[2]),2);result=calculate(calculate(calculate(x,y,0),z,0),0,4);environment();if(row[4]!=0xffffffffu)result=row[4];return floating(result);
}
static void finish(u32 target,const u32*args,unsigned count){u32 sum=target;unsigned i;effects();for(i=0;i<count;i++)sum+=args[i];marker[ordinal&3]^=sum;page=ordinal;environment();}
void func_15085710(s16 a,s16 b,s32 c){u32 args[]={(u32)(s32)a,(u32)(s32)b,(u32)c};record(0x15085710,args,3,0);finish(0x15085710,args,3);}
u16 func_10010F30(s32 a,u16 b,u8 c,s16 d,u8 f){u32 args[]={(u32)a,b,c,(u32)(s32)d,f};record(0x10010f30,args,5,0);finish(0x10010f30,args,5);return ordinal;}
s32 func_151BF340(u8 a,s32 b){u32 args[]={a,(u32)b};record(0x151bf340,args,2,0);finish(0x151bf340,args,2);return 0;}
s32 func_151BF0C8(struct17*position){u32 args[]={locate(position)};record(0x151bf0c8,args,1,position);finish(0x151bf0c8,args,1);return 0;}
void*func_151BEEE0(f32 value,struct17*position,s32 fieldFC,u8 field11B,u8 mode,u8 flag,s32 field60,u8 field0C,s32 field01){u32 args[]={bits(value),locate(position),(u32)fieldFC,field11B,mode,flag,(u32)field60,field0C,(u32)field01};record(0x151beee0,args,9,position);finish(0x151beee0,args,9);return 0;}
__attribute__((used,externally_visible)) int main(int argc,char**argv){FILE*f;u32 count,n,i,j,index,wanted[16],last,result,want_result;
 if((u32)D_800D1548!=(u32)&D_800CC2D0[26])return 47;
 if(argc!=2||!(f=fopen(argv[1],"rb"))||fread(&count,4,1,f)!=1)return 41;
 for(index=0;index<count;index++){
  if(fread(row,4,8,f)!=8||fread(initial,1,NBYTES,f)!=NBYTES||fread(expected,1,NBYTES,f)!=NBYTES||fread(&n,4,1,f)!=1)return 41;
  decode();ordinal=output_count=index_actor=0;N228_indirect=row[5];setcsr(0x1f80|(rm(row[2])<<13));result=call_target((u8*)&storage.value);encode();
  if(ordinal!=n||memcmp(actual,expected,NBYTES)){for(i=0;i<NBYTES;i++)if(actual[i]!=expected[i])break;fprintf(stderr,"case %u public %u calls %u expected %u\n",index,i,ordinal,n);return 42;}
  for(i=0;i<n;i++){if(fread(wanted,4,16,f)!=16)return 41;if(memcmp(wanted,observed[i],64)){for(j=0;j<16;j++)if(wanted[j]!=observed[i][j])break;fprintf(stderr,"case %u call %u field %u got %x expected %x\n",index,i,j,observed[i][j],wanted[j]);return 42;}}
  if(fread(&last,4,1,f)!=1||fread(&want_result,4,1,f)!=1)return 41;if(((csr()>>13)&3)!=last||result!=want_result){fprintf(stderr,"case %u result %u expected %u rounding %u expected %u\n",index,result,want_result,(csr()>>13)&3,last);return 42;}
 }
 if(fgetc(f)!=EOF)return 41;fclose(f);return 0;
}
'''

def main(*, installed=False):
    e.prepare(installed=installed);native=p.O/'native-v2';assert not native.exists();native.mkdir()
    for suffix in ('runtime.c','runtime.h'):(native/('native_'+suffix)).write_bytes((p.TOOLROOT/'tests/fixtures'/('game_actor_corner_quad_1506e2cc_'+suffix)).read_bytes())
    (native/'harness.c').write_bytes(harness().encode())
    corpus=[c for c in e.cases() if not c.connected];vectors=native/'vectors.bin';rm=lambda n:(0,3,2,1)[n&3]
    with vectors.open('wb') as f:
        f.write(struct.pack('<I',2*len(corpus)))
        for indirect in (0,1):
            for c in corpus:
                initial=e.fixture(c);want=e.reference(initial,c)
                f.write(struct.pack('<8I',c.effects,c.pattern,c.fcsr,c.seed,c.distance_override&0xffffffff,indirect,c.active,c.mode));f.write(canonical(initial));f.write(canonical({**initial,**want['public']}));f.write(struct.pack('<I',len(want['calls'])))
                for (target,args),(page,csr,snapshot) in zip(want['calls'],want['observations']):
                    if target==e.BOUNDS:args=(args[0],0,0,0)
                    elif target==e.DISTANCE:args=(0,)
                    values=[0]*16;values[0]=target;values[1:1+len(args)]=args;values[10:10+len(snapshot)]=snapshot;values[13]=page;values[14]=rm(csr);f.write(struct.pack('<16I',*values))
                f.write(struct.pack('<2I',rm(want['fcsr']),want['result']))
    source=(p.O/'selected-source.c').read_text();a,b=p.function_span(source,p.FN);body=source[a:b]
    caller=native/'caller.c';caller.write_bytes(b'#include <ultra64.h>\nextern u32 N228_indirect;\ns32 func_151BECB8(u8*);\ns32 call_target(u8*object){s32(*volatile callback)(u8*)=func_151BECB8;return N228_indirect?callback(object):func_151BECB8(object);}\n')
    flags=['gcc','-m32','-std=gnu11','-ffreestanding','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-D_LANGUAGE_C','-D_FINALROM','-DF3DEX_GBI_2','-D_MIPS_SZLONG=32','-I','conker/include','-I','conker/include/2.0L','-I',str(native),'-mfpmath=sse','-msse2','-fstrict-aliasing','-fno-builtin','-frounding-math','-fno-fast-math','-ffp-contract=off','-Werror=lto-type-mismatch','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-Wl,--defsym,D_800D1548=D_800CC2D0+21112']
    runroot=Path(tempfile.mkdtemp(prefix='cbfd-n228-native-'));shutil.copyfile(vectors,runroot/'vectors.bin');assert p.sha(vectors)==p.sha(runroot/'vectors.bin')
    def run(label,content,opt='-O2',lto=False,expected=0):
        src=native/(label+'-target.c');src.write_bytes((PREFIX+content+'\n').encode());exe=native/(label+'.elf');cmd=flags+[opt]+(['-flto'] if lto else [])+[str(src),str(caller),str(native/'harness.c'),str(native/'native_runtime.c'),'-o',str(exe)]
        q=subprocess.run(cmd,cwd=p.R,capture_output=True,text=True);(native/(label+'-build.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,(label,q.stderr[-2200:])
        dst=runroot/exe.name;shutil.copyfile(exe,dst);dst.chmod(0o700);assert p.sha(dst)==p.sha(exe);q=subprocess.run([str(dst),str(runroot/'vectors.bin')],capture_output=True,text=True);(native/(label+'-run.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==expected,(label,q.returncode,q.stdout,q.stderr)
        row=dict(label=label,exit=q.returncode,command=cmd,executions=2*len(corpus) if not expected else 0);print(json.dumps({k:v for k,v in row.items() if k!='command'}),flush=True);return row
    rows=[run(label,body,opt,lto) for label,opt,lto in (('O0','-O0',False),('O2','-O2',False),('O3','-O3',False),('LTO','-O2',True))]
    controls=[('actor-stride','actor++;','actor += 2;'),('threshold','< 43.0f','< 42.0f'),('wrong-mode','case 2: mode = 2;','case 2: mode = 0;'),('tag-lane','volume->tag','owner->field0C'),('lost-hit-result','noHit = 0;','noHit = 1;'),('early-exit','actor++;','if (!noHit) break; actor++;'),('live-selector','owner->field01','initialSelector')]
    negatives=[]
    for label,old,new in controls:
        assert old in body;content=body.replace(old,new)
        if label=='live-selector':content=content.replace('s32 noHit = 1;','s32 noHit = 1;\n    s32 initialSelector = owner->field01;')
        negatives.append(run(label,content,expected=42))
    bad=native/'bad-result.c';bad.write_bytes((PREFIX+'void func_151BECB8(u8*object){}\n').encode());q=subprocess.run(flags+['-fsyntax-only',str(bad)],cwd=p.R,capture_output=True,text=True);(native/'bad-result.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode and 'conflicting types' in q.stderr
    report=dict(cases_per_profile=2*len(corpus),executions=8*len(corpus),profiles=rows,public_bytes_compared=sum(n for a,n in REGIONS),typed_26_record_812_byte_actor_array_and_308_byte_owner=True,all9_factory_lanes_and_all8_live_escaped_float_outputs=True,direct_and_volatile_s32_u8_pointer_callback_separate_TU=True,strict_aliasing_trapping_UBSan=True,LTO_profile=True,rounding_modes=4,effective_semantic_controls=len(negatives),wrong_result_type_rejected=True,owner_field_and_actor_table_callback_mutations=True,near_threshold_and_quiet_NaN_infinity_subnormal_signed_zero=True,native_FP_status_flags_signaling_NaN_and_hardware_traps_not_claimed=True,providers_are_typed_contract_stubs_not_reconstructed_implementations=True,vectors_sha256=p.sha(vectors),owned_temp_root=str(runroot),source_installed=installed,matching_credit=0)
    (p.O/'native-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps({k:v for k,v in report.items() if k!='profiles'}),flush=True)

if __name__=='__main__':main()
