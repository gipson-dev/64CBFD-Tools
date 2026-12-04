"""Typed disjoint native32 fixtures with BE-normalized fields and real provider C."""
import json,struct
from tools.experiments import game_object_group_callbacks_15113e54_match as p
from tools.tests import game_object_group_callbacks_15113e54_guest as g
from tools.tests import game_object_group_callbacks_15113e54_sdk as sdk
from tools.tests.test_game_projected_packet_draw import native_command
ROWS=1238;ROW_SIZE=10912;MAX_CALLS=40
HEADER='''#include <ultra64.h>
extern s32 D_800DBEF0;
extern u32 D_800DBF98,D_80087380;
extern u8 *D_800DBEF4,*D_800D23C0;
void func_15113E54(s32);
void func_151193F4(u8*);
'''
DRIVER=r'''
s32 D_800DBEF0;u32 D_800DBF98,D_80087380;u8 *D_800DBEF4,*D_800D23C0;
static CallbackRecord15113E54 records[2][16];
static ObjectCallbackGroup13D350 groups[2][3];
extern const u8 fixture_data[],fixture_end[];
static u32 mode,marker,ncalls,observed[40][2],row_index;
static u32 get32(const u8*p){return ((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static u32 get16(const u8*p){return ((u32)p[0]<<8)|p[1];}
static void set32(u8*p,u32 v){p[0]=v>>24;p[1]=v>>16;p[2]=v>>8;p[3]=v;}
static void set16(u8*p,u32 v){p[0]=v>>8;p[1]=v;}
static void copy(u8*d,const u8*s,u32 n){u32 i;for(i=0;i<n;i++)d[i]=s[i];}
static u32 equal(const u8*a,const u8*b,u32 n){u32 i;for(i=0;i<n;i++)if(a[i]!=b[i])return 0;return 1;}
static u32 record_id(u8*p){u32 a=(u32)p,k;for(k=0;k<2;k++)if(a>=(u32)records[k]&&a<(u32)(records[k]+16))return k*16+(a-(u32)records[k])/0xA0;return 0xFFFFFFFFU;}
static void log_call(u32 id,u8*p){if(ncalls<40){observed[ncalls][0]=id;observed[ncalls][1]=record_id(p);}ncalls++;}
static void service(u32 id,u8*p){
 CallbackRecord15113E54*r=(CallbackRecord15113E54*)p;log_call(id,p);marker++;
 if(ncalls!=1)return;
 if(mode==1){D_800DBEF4=(u8*)records[1];D_800DBEF0=0;D_800DBF98=0;}
 else if(mode==2){D_800D23C0=(u8*)groups[1];D_80087380=2;}
 else if(mode==3){((ObjectCallbackGroup13D350*)D_800D23C0)[0].count=0;r->x=-7;r->y=11;r->z=-13;r->value=127;}
 else if(mode==4)D_80087380=0xFFFFFFFFU;
 else if(mode==5){((CallbackRecord15113E54*)D_800DBEF4)[2].dead=1;((ObjectCallbackGroup13D350*)D_800D23C0)[0].keys[1]=0x2005;}
 /* mode6's private guest home writes have no portable native equivalent. */
}
static void service_a(u8*p){service(0,p);}
static void service_b(u8*p){service(1,p);}
static void real_provider(u8*p){log_call(2,p);func_151193F4(p);}
static void load_record(CallbackRecord15113E54*r,const u8*src){
 u32 fn=get32(src+0x38);copy((u8*)r,src,160);r->current=(s16)get16(src+0x12);r->rate=(s32)get32(src+0x3C);
 r->x=(s16)get16(src+0x5A);r->y=(s16)get16(src+0x5C);r->z=(s16)get16(src+0x5E);
 r->step=(s32)get32(src+0x7C);r->value=(s32)get32(src+0x80);r->origin=(s32)get32(src+0x84);
 r->callback=fn==0x1F000000U?service_a:fn==0x1F000100U?service_b:real_provider;
}
static u32 check_record(CallbackRecord15113E54*r,const u8*want){
 u8 image[160];copy(image,(u8*)r,160);set16(image+0x12,(u16)r->current);set32(image+0x3C,(u32)r->rate);
 set16(image+0x5A,(u16)r->x);set16(image+0x5C,(u16)r->y);set16(image+0x5E,(u16)r->z);
 set32(image+0x7C,(u32)r->step);set32(image+0x80,(u32)r->value);set32(image+0x84,(u32)r->origin);
 if(r->callback==service_a)set32(image+0x38,0x1F000000U);else if(r->callback==service_b)set32(image+0x38,0x1F000100U);else if(r->callback==real_provider)set32(image+0x38,0x151193F4U);else return 0;
 return equal(image,want,160);
}
static void load_group(ObjectCallbackGroup13D350*r,const u8*s){u32 j;r->unknown0=(u16)get16(s);r->count=(u16)get16(s+2);r->unknown4=get32(s+4);for(j=0;j<8;j++)r->keys[j]=(u16)get16(s+8+2*j);}
static u32 check_group(ObjectCallbackGroup13D350*r,const u8*s){u32 j;if(r->unknown0!=get16(s)||r->count!=get16(s+2)||r->unknown4!=get32(s+4))return 0;for(j=0;j<8;j++)if(r->keys[j]!=get16(s+8+j*2))return 0;return 1;}
static u32 run_one(const u8*row){
 u32 i,k,n=get32(row+12),arg=get32(row+8);const u8*s=row+16;mode=get32(row);ncalls=0;
 D_800DBEF0=(s32)get32(s);D_800DBF98=get32(s+4);D_80087380=get32(s+8);D_800DBEF4=(u8*)records[get32(s+12)];D_800D23C0=(u8*)groups[get32(s+16)];marker=get32(s+20);s+=24;
 for(k=0;k<2;k++)for(i=0;i<16;i++){load_record(&records[k][i],s);s+=160;}
 for(k=0;k<2;k++)for(i=0;i<3;i++){load_group(&groups[k][i],s);s+=24;}
 func_15113E54((s32)arg);
 if((u32)D_800DBEF0!=get32(s)||D_800DBF98!=get32(s+4)||D_80087380!=get32(s+8)||D_800DBEF4!=(u8*)records[get32(s+12)]||D_800D23C0!=(u8*)groups[get32(s+16)]||marker!=get32(s+20))return 1;s+=24;
 for(k=0;k<2;k++)for(i=0;i<16;i++){if(!check_record(&records[k][i],s))return 2;s+=160;}
 for(k=0;k<2;k++)for(i=0;i<3;i++){if(!check_group(&groups[k][i],s))return 3;s+=24;}
 if(ncalls!=n||n>40)return 4;for(i=0;i<n;i++)if(observed[i][0]!=get32(s+8*i)||observed[i][1]!=get32(s+8*i+4))return 5;
 return 0;
}
int run_cases(void){u32 status;if(((u32)fixture_end-(u32)fixture_data)!=1238U*10912U)return 90;for(row_index=0;row_index<1238;row_index++){status=run_one(fixture_data+row_index*10912);if(status){__asm__ volatile("int $0x80"::"a"(4),"b"(1),"c"(&row_index),"d"(4):"memory");return status;}}return 0;}
'''
def image(m,base,n):return bytes(m[base+i] for i in range(n))
def globals_image(m):
 objs=g.read(m,g.OBJECTS)
 return struct.pack('>6I',g.read(m,g.TOTAL),g.read(m,g.TAIL),g.read(m,g.GROUPS),0 if objs==g.A else 1,0 if g.read(m,g.TABLE)==g.TA else 1,g.read(m,g.MARK))
def fixture_rows():
 corpus=[c for c in g.cases() if not c.alias];assert len(corpus)==ROWS;chunks=[]
 for c in corpus:
  initial=g.fixture(c);expected,calls,_=g.reference(initial,c);assert len(calls)<=MAX_CALLS
  row=struct.pack('>4I',c.mode,c.provider,g.U(c.arg0),len(calls))
  for m in (initial,expected):row+=globals_image(m)+image(m,g.A,16*160)+image(m,g.B,16*160)+image(m,g.TA,72)+image(m,g.TB,72)
  for fn,args in calls:
   address=args[0];id=(address-g.A)//160 if g.A<=address<g.A+16*160 else 16+(address-g.B)//160;assert 0<=id<32
   row+=struct.pack('>2I',{g.SERVICE_A:0,g.SERVICE_B:1,g.PROVIDER:2}[fn],id)
  row+=bytes((MAX_CALLS-len(calls))*8);assert len(row)==ROW_SIZE;chunks.append(row)
 path=p.O/'native-v3-fixtures.bin';data=b''.join(chunks)
 if path.exists():assert path.read_bytes()==data
 else:path.write_bytes(data)
 (p.O/'native-v3-case-map.json').write_bytes((json.dumps([vars(c) for c in corpus],indent=2)+'\n').encode());return path
def command(profile):return native_command(profile)+['-fstrict-flex-arrays=3','-fstrict-aliasing','-fsanitize=undefined','-fsanitize-undefined-trap-on-error','-fno-builtin']
def compile_and_run(label,text,assembly,profile='-O2',must_fail=False,extras=(),expected_cases=ROWS):
 src=p.O/(label+'.c');binary=p.O/label;src.write_bytes(text.encode());args=command(profile)+list(extras)+[str(src),str(assembly),'-o',str(binary)];q=p.subprocess.run(args,cwd=p.R,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and not q.stderr,(label,q.stderr[-3500:])
 result=p.subprocess.run([str(binary)],cwd=p.R,capture_output=True);(p.O/(label+'-run.bin')).write_bytes(result.stdout+result.stderr)
 if must_fail:assert result.returncode!=0,(label,'Ineffective native control')
 else:assert result.returncode==0,(label,result.returncode,struct.unpack('<I',result.stdout[:4])[0] if len(result.stdout)>=4 else result.stdout)
 return dict(label=label,cases=expected_cases,exit_code=result.returncode)
def main():
 data=fixture_rows();asm=p.O/'native-v3-rows.S';asm.write_bytes(('.section .rodata\n.globl fixture_data\nfixture_data:\n.incbin "'+data.relative_to(p.R).as_posix()+'"\n.globl fixture_end\nfixture_end:\n.text\n.globl _start\n_start:\n andl $-16,%esp\n call run_cases\n movl %eax,%ebx\n movl $1,%eax\n int $0x80\n.section .note.GNU-stack,"",@progbits\n').encode())
 prefix=HEADER+sdk.group_type()+sdk.VIEW;body=sdk.body();provider=(p.O/'registered-provider-source.c').read_text();text=prefix+body+'\n'+provider+'\n'+DRIVER
 results=[compile_and_run('native-v3-'+profile[1:],text,asm,profile) for profile in ('-O0','-O2','-O3')]
 paths=[]
 for name,source in [('target',HEADER+sdk.group_type()+body),('provider',HEADER+provider),('driver',prefix+DRIVER)]:
  path=p.O/('native-v3-lto-'+name+'.c');path.write_bytes(source.encode());paths.append(path)
 binary=p.O/'native-v3-LTO';q=p.subprocess.run(command('-O2')+['-flto',*[str(path) for path in paths],str(asm),'-o',str(binary)],cwd=p.R,capture_output=True,text=True);(p.O/'native-v3-LTO-compile.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and not q.stderr,q.stderr[-3500:];r=p.subprocess.run([str(binary)],cwd=p.R,capture_output=True);assert r.returncode==0,(r.returncode,r.stdout)
 wrong=p.O/'native-v3-wrong-arity.c';wrong.write_bytes((text.replace('func_15113E54((s32)arg);','func_15113E54((s32)arg,0);')).encode());q=p.subprocess.run(command('-O2')+['-c',str(wrong),'-o',str(p.O/'native-v3-wrong-arity.o')],cwd=p.R,capture_output=True,text=True);(p.O/'native-v3-wrong-arity.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode!=0 and 'argument' in q.stderr.lower()
 mutations={'count_add':body.replace('(u32)D_800DBEF0 - D_800DBF98','(u32)D_800DBEF0 + D_800DBF98'),'flags_mask':body.replace('record[0x6F] & 0x40) == 0x40','record[0x6F] & 0x20) == 0x20'),'group_kind':body.replace('.keys[0] >> 12) == 2','.keys[0] >> 12) == 3'),'first_copy':body.replace('if (member != 0)','if (member == 0)'),'copy_x_to_y':body.replace('*(s16 *)(record + 0x5A) = (s16)saved_x;','*(s16 *)(record + 0x5C) = (s16)saved_x;')}
 witnesses={'count_add':336,'flags_mask':112,'group_kind':56,'first_copy':56,'copy_x_to_y':56};control_rows=[]
 for label,mutated in mutations.items():
  assert mutated!=body;index=witnesses[label];control_asm=p.O/('native-v3-control-'+label+'-rows.S')
  text_asm=asm.read_text();incbin='.incbin "'+data.relative_to(p.R).as_posix()+'"';assert text_asm.count(incbin)==1
  control_asm.write_bytes(text_asm.replace(incbin,incbin+','+str(index*ROW_SIZE)+','+str(ROW_SIZE)).encode())
  driver=DRIVER.replace('1238U*10912U','1U*10912U').replace('row_index<1238','row_index<1')
  result=compile_and_run('native-v3-control-'+label,prefix+mutated+'\n'+provider+'\n'+driver,control_asm,must_fail=True,expected_cases=1)
  control_rows.append(dict(result,witness_corpus_index=index))
 missing_attribute=prefix.replace(' __attribute__((strict_flex_array(0)))','');assert missing_attribute!=prefix
 index=1236;control_asm=p.O/'native-v3-missing-counted-attribute-rows.S';text_asm=asm.read_text();incbin='.incbin "'+data.relative_to(p.R).as_posix()+'"';assert text_asm.count(incbin)==1
 control_asm.write_bytes(text_asm.replace(incbin,incbin+','+str(index*ROW_SIZE)+','+str(ROW_SIZE)).encode())
 driver=DRIVER.replace('1238U*10912U','1U*10912U').replace('row_index<1238','row_index<1')
 counted_control=compile_and_run('native-v3-missing-counted-attribute',missing_attribute+body+'\n'+provider+'\n'+driver,control_asm,must_fail=True,expected_cases=1);assert counted_control['exit_code']==-4,counted_control
 out=dict(function=p.FN,cases_per_profile=ROWS,native_executions=ROWS*3,separate_TU_LTO_cases=ROWS,native_mutation_controls=list(mutations),effective_runtime_controls=control_rows,wrong_arity_rejected=True,typed_disjoint_records_and_groups=True,global_strict_flex_arrays=3,counted_stream_field_attribute=0,above_inline_capacity_cases=2,missing_field_attribute_control=counted_control,explicit_BE_field_normalization_and_function_pointer_IDs=True,strict_aliasing_and_trapping_UBSan=True,actual_registered_provider_C_executed=True,unbacked_counts_and_incompatible_aliases_guest_only=True,private_home_writes_guest_only=True,fixture_bytes=data.stat().st_size,results=results,source_installed=False,matching_credit=0)
 (p.O/'native-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
