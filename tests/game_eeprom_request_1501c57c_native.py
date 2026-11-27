"""Actual C against an independent EEPROM state/call reference, native32 and UBSan."""
from pathlib import Path
from tools.experiments import game_eeprom_request_1501c57c_packet as target_packet
import hashlib,json,struct,subprocess,sys
from tools.experiments.game_remaining_donor_candidates import function_span
R=target_packet.ROOT;O=target_packet.OUT
HEADER='''typedef unsigned char u8; typedef signed char s8; typedef int s32; typedef unsigned int u32;
typedef struct { u32 words[6]; } OSMesgQueue;
#define NULL ((void *)0)
#define EEPROM_TYPE_16K 2
extern s8 D_80082BB4,D_800BE3EC; extern u8 D_80084068; extern OSMesgQueue D_800BE900; extern u8 *D_800BE3F0;
s32 func_151DCFD8(s32); s32 func_151DD460(OSMesgQueue *);
void func_150064E0(void); s32 func_15006590(s32); s32 func_15006BEC(s32); void func_1500707C(s32);
void func_15007168(void); void func_1500727C(void); void func_15007360(void); void func_15007440(void); void func_15007558(void);
void func_10004074(void *); void func_1501C57C(void);
typedef char CheckPointers[(sizeof(void*)==4)?1:-1]; typedef char CheckQueue[(sizeof(OSMesgQueue)==24)?1:-1];
'''
HARNESS=r'''
s8 D_80082BB4,D_800BE3EC; u8 D_80084068; OSMesgQueue D_800BE900; u8 *D_800BE3F0;
typedef struct { u8 request,type,slot,buffer,queue[24]; u32 mark[4]; } World;
typedef struct { u32 code,arg; } Event;
typedef char CheckWorld[(sizeof(World)==44)?1:-1];
static u8 first[32],second[32]; static u32 marks[4],mask; static s32 probe_result; static Event actual_events[8]; static u32 actual_count,fixture_error;
static u8 *buffer(u32 n){return n==0?NULL:n==1?first+8:second+8;}
static World load(void){World w;u32 i;w.request=(u8)D_80082BB4;w.type=D_80084068;w.slot=(u8)D_800BE3EC;w.buffer=D_800BE3F0==NULL?0:D_800BE3F0==first+8?1:D_800BE3F0==second+8?2:3;for(i=0;i<24;i++)w.queue[i]=((u8*)&D_800BE900)[i];for(i=0;i<4;i++)w.mark[i]=marks[i];return w;}
static void save(const World*w){u32 i;D_80082BB4=(s8)w->request;D_80084068=w->type;D_800BE3EC=(s8)w->slot;D_800BE3F0=buffer(w->buffer);for(i=0;i<24;i++)((u8*)&D_800BE900)[i]=w->queue[i];for(i=0;i<4;i++)marks[i]=w->mark[i];}
static void effect(World*w,u32 stage){u32 i;if(!(mask&(1u<<stage)))return;w->request=(u8)(w->request+1+stage*3);w->type=(u8)(w->type+1+stage*5);w->slot^=(u8)(0xa5+stage);w->buffer=(u8)((w->buffer+1)%3);for(i=0;i<24;i++)w->queue[i]^=(u8)(i*7+stage+1);for(i=0;i<4;i++)w->mark[i]^=0x12345678u+stage*0x10101u+i;}
static u32 stage_for(u32 code){return code==1?0:code==2?1:code==20?3:2;}
static s32 service(u32 code,u32 arg){World w=load();if(actual_count>=8){fixture_error=1;return 0;}actual_events[actual_count].code=code;actual_events[actual_count++].arg=arg;effect(&w,stage_for(code));save(&w);return code==2?probe_result:(s32)(0x87654320u+code);}
__attribute__((noipa)) s32 func_151DCFD8(s32 m){return service(1,(u32)m);}
__attribute__((noipa)) s32 func_151DD460(OSMesgQueue*q){return service(2,(u32)q);}
__attribute__((noipa)) void func_150064E0(void){(void)service(3,0);}
__attribute__((noipa)) void func_15007168(void){(void)service(4,0);}
__attribute__((noipa)) s32 func_15006590(s32 n){return service(11,(u32)n);}
__attribute__((noipa)) s32 func_15006BEC(s32 n){return service(12,(u32)n);}
__attribute__((noipa)) void func_1500707C(s32 n){(void)service(13,(u32)n);}
__attribute__((noipa)) void func_1500727C(void){(void)service(14,0);}
__attribute__((noipa)) void func_15007360(void){(void)service(15,0);}
__attribute__((noipa)) void func_15007440(void){(void)service(16,0);}
__attribute__((noipa)) void func_15007558(void){(void)service(17,0);}
__attribute__((noipa)) void func_10004074(void*p){(void)service(20,(u32)p);}
static void ref_service(World*w,Event*events,u32*n,u32 code,u32 arg){events[*n].code=code;events[(*n)++].arg=arg;effect(w,stage_for(code));}
static void reference(World*w,Event*events,u32*n){u32 code;
 ref_service(w,events,n,1,0);
 if(w->request==0)return;
 if(w->type!=2){ref_service(w,events,n,2,(u32)&D_800BE900);w->type=(u8)probe_result;}
 if(w->type!=2){if(w->request==1)ref_service(w,events,n,3,0);else if(w->request==4)ref_service(w,events,n,4,0);w->request=0;return;}
 if(w->request>=1&&w->request<=7){code=10+w->request;ref_service(w,events,n,code,code<=13?(u32)(s32)(s8)w->slot:0);}
 w->request=0;
 if(w->buffer){u32 pointer=(u32)(buffer(w->buffer)-8);ref_service(w,events,n,20,pointer);w->buffer=0;}
}
static void report(u32 a,u32 b,u32 c,u32 d){u32 x[4]={a,b,c,d};__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(x),"d"(16):"memory");}
static u32 check(u32 request,u32 type,u32 slot,u32 bits,u32 present,s32 ret,u32 ordinal){World initial,expected,actual;Event events[8];u32 n=0,i;initial.request=(u8)request;initial.type=(u8)type;initial.slot=(u8)slot;initial.buffer=(u8)present;for(i=0;i<24;i++)initial.queue[i]=(u8)(i*17+request*13+type*11+slot*5);for(i=0;i<4;i++)initial.mark[i]=0x13579bdfu+i*0x10203u+request+type*11;mask=bits;probe_result=ret;expected=initial;reference(&expected,events,&n);save(&initial);actual_count=fixture_error=0;func_1501C57C();actual=load();
 if(fixture_error||actual_count!=n){report(ordinal,1,actual_count,n);return 42;}
 for(i=0;i<n;i++)if(actual_events[i].code!=events[i].code||actual_events[i].arg!=events[i].arg){report(ordinal,2,i,actual_events[i].code);return 42;}
 for(i=0;i<sizeof(World);i++)if(((u8*)&actual)[i]!=((u8*)&expected)[i]){report(ordinal,3,i,((u8*)&actual)[i]);return 42;}
 return 0;}
static s32 run(void){u32 rq,ty,m,p,sl,r,ordinal=0,code;static const u32 masks[4]={0,1,3,15};static const s32 results[8]={0,1,2,3,-254,258,-1,0x12340002};
 for(rq=0;rq<256;rq++)for(ty=0;ty<256;ty++)for(m=0;m<4;m++)for(p=0;p<2;p++){r=(rq^ty^m)&7;sl=(rq+ty*3)&255;code=check(rq,ty,sl,masks[m],p,results[r],ordinal++);if(code)return (s32)code;}
 for(sl=0;sl<256;sl++)for(rq=0;rq<8;rq++)for(ty=1;ty<=2;ty++)for(m=0;m<2;m++)for(p=0;p<2;p++){code=check(rq,ty,sl,m?15:0,p,2,ordinal++);if(code)return (s32)code;}
 for(r=0;r<256;r++)for(rq=0;rq<8;rq++)for(m=0;m<4;m++)for(p=0;p<2;p++){code=check(rq,1,128,masks[m],p,(s32)(0x12340000u+r),ordinal++);if(code)return (s32)code;}
 report(ordinal,0,0,0);return 0;}
__attribute__((force_align_arg_pointer,noreturn))void _start(void){s32 code=run();__asm__ volatile("int $0x80"::"a"(1),"b"(code):"memory");__builtin_unreachable();}
'''
def main():
 target_packet.prepare()
 source=(O/'selected-source.c').read_text();a,z=function_span(source,'func_1501C57C');body=source[a:z]
 assert hashlib.sha256(source.encode()).hexdigest()=='f981b212c2b1ebc800daafc7a22161af22c15dc1b770a3a5ff32cdd4e1b85d45'
 (O/'native-dispatch.h').write_text(HEADER);(O/'native-dispatch-fixture.c').write_text('#include "native-dispatch.h"\n'+HARNESS)
 flags=['cc','-m32','-std=gnu99','-ffreestanding','-fno-builtin','-nostdlib','-static','-fno-pie','-no-pie','-fno-stack-protector','-fstrict-aliasing','-fsanitize=undefined','-fno-sanitize-recover=all','-fsanitize-undefined-trap-on-error','-flto','-Werror=lto-type-mismatch','-Wall','-Wextra','-Werror','-Wno-misleading-indentation']
 def run(name,text,opt,want):
  path=O/(name+'.c');path.write_text('#include "native-dispatch.h"\n__attribute__((noipa))\n'+text+'\n');exe=path.with_suffix('.exe');p=subprocess.run([*flags,opt,str(path),str(O/'native-dispatch-fixture.c'),'-o',str(exe)],capture_output=True,text=True);(O/(name+'-compile.txt')).write_text(p.stdout+p.stderr);assert p.returncode==0,(name,p.stderr[-1500:])
  p=subprocess.run([str(exe)],capture_output=True,timeout=60);values=list(struct.unpack('<4I',p.stdout))if len(p.stdout)==16 else p.stdout.hex();q=dict(name=name,opt=opt,exit=p.returncode,diagnostic=values,source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),binary_sha256=hashlib.sha256(exe.read_bytes()).hexdigest());assert p.returncode==want and len(p.stdout)==16,(q,p.stderr)
  if want==0:assert values==[557056,0,0,0]
  print(json.dumps(q),flush=True);return q
 profiles=[run('native'+opt,body,opt,0)for opt in('-O0','-O2','-O3')]
 stale=body.replace('    s32 delay;','    s32 delay;\n    s32 request;').replace('D_80082BB4','request').replace('request = 0;','D_80082BB4 = 0;').replace('    func_151DCFD8(0);','    func_151DCFD8(0);\n    request = D_80082BB4;')
 block='''            D_80082BB4 = 0;
            if (D_800BE3F0 != NULL) {
                func_10004074(D_800BE3F0 - 8);
                D_800BE3F0 = NULL;
            }''';assert block in body
 moved=block.replace('            D_80082BB4 = 0;\n','')+'\n            D_80082BB4 = 0;'
 controls={'skip-zero-poll':body.replace('func_151DCFD8(0);','if (D_80082BB4 != 0) func_151DCFD8(0);',1),'stale-request-after-probe':stale,'untruncated-probe-result':body.replace('D_80084068 = func_151DD460(&D_800BE900);','D_80084068 = func_151DD460(&D_800BE900) == EEPROM_TYPE_16K ? EEPROM_TYPE_16K : 0;',1),'unsigned-slot':body.replace('(D_800BE3EC)','((u8)D_800BE3EC)'),'wrong-supported-handler':body.replace('func_15007558();','func_15007440();',1),'wrong-failure-handler':body.replace('func_15007168();','func_150064E0();',1),'clear-request-after-free':body.replace(block,moved,1),'wrong-allocation-header':body.replace('D_800BE3F0 - 8','D_800BE3F0 - 7',1),'keep-provider-buffer':body.replace('D_800BE3F0 = NULL;','(void)D_800BE3F0;',1),'skip-free':body.replace('func_10004074(D_800BE3F0 - 8);','(void)D_800BE3F0;',1),'positive-only-request':body.replace('if (D_80082BB4 != 0)','if (D_80082BB4 > 0)',1)}
 negatives=[]
 for name,text in controls.items():assert text!=body,name;negatives.append(run('control-'+name,text,'-O2',42))
 q=dict(cases_per_profile=557056,profiles=profiles,effective_controls=negatives,all256_request_type_slot_bytes=True,all256_probe_low_bytes=True,provider_mutations_before_gate_after_probe_handler_and_free=True,NULL_and_both_buffer_banks=True,strict_aliasing_UBSan_traps_and_LTO_types=True,providers_in_separate_translation_unit=True,actual_source_sha256=hashlib.sha256(source.encode()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'native.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k not in('profiles','effective_controls')}),flush=True);return q
if __name__=='__main__':main()
