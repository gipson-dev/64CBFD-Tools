"""Typed native32 objects and independently generated cleanup transcript fixtures."""
import json,struct
from tools.experiments import game_sequence_resource_cleanup_1501e540_match as p
from tools.tests import game_sequence_resource_cleanup_1501e540_guest as g
from tools.tests import game_sequence_resource_cleanup_1501e540_sdk as sdk
from tools.tests.test_game_projected_packet_draw import native_command
PROBE=sdk.PROTO+'void invoke_cleanup(s32 slot){func_1501E540(slot);}\n'
def hash_values(m):
    for name in g.NAMES:
        for slot in (0,1):yield g.read(m,g.SYMS[name]+4*slot)
    yield g.read(m,g.SYMS['D_800C3D50'])
    for slot in (0,1):
        for i in range(30):yield g.read(m,g.SYMS['D_800C3960']+slot*120+i*4)
    for base in (g.HEADER,g.HEADER_B):
        for off in range(0,8,2):yield g.read(m,base+off,2)
    for base in (g.ROOT,g.ROOT_B):
        for off in (0,4):yield g.read(m,base+off)
    for base in (g.DESC,g.DESC_B):
        for i in range(32):
            at=base+i*64
            for off in (0,4,56):yield g.read(m,at+off)
            for off in (*range(8,56),*range(60,64)):yield m[at+off]
    for base in (g.GATES,g.GATES_B):
        for i in range(32):yield g.read(m,base+i*2,2)
def digest(m):
    h=2166136261
    for v in hash_values(m):h=g.U((h^v)*16777619)
    return h
def corpus():
    seen=set()
    for c in g.cases():
        if c.mode==7:continue
        c=g.replace(c,phase=0)
        if c not in seen:seen.add(c);yield c
def fixture_rows():
    chunks=[];cases=list(corpus())
    for c in cases:
        initial=g.fixture(c);expected,calls,observations=g.reference(initial,c)
        fields=[c.slot,c.count,c.pattern,c.mode,c.seed,c.root,c.nulls,len(calls),digest(expected)]
        for (_,args),obs in zip(calls,observations):fields.extend([args[0],*obs])
        chunks.append(struct.pack('>'+str(len(fields))+'I',*fields))
    path=p.O/'native-fixtures.bin';data=b''.join(chunks)
    if path.exists():assert path.read_bytes()==data
    else:path.write_bytes(data)
    (p.O/'native-case-map.json').write_bytes((json.dumps([vars(c) for c in cases],indent=2)+'\n').encode());return path,cases
DRIVER=r'''
s32 D_800C3668[2]; SequenceRuntime49D30 *D_800C3A50[2];
u8 *D_800C3958[2], *D_800C3960[2][30];
u16 *D_800C35C8[2], *D_800C35D0[2], *D_800C35D8[2];
u8 **D_800C35E0[2]; void *D_800C3D50;
static SequenceHeader49D30 headers[2];static SequenceDescriptor49D30 roots[2];
static SequenceRuntime49D30 desc[2][32];static u16 gates[2][32];
static u8 opaque[0x40200];
extern const u8 fixture_data[],fixture_end[];
void invoke_cleanup(s32);
static const u8 *expected_calls;static u32 slot,mode,ordinal,failed;
static u32 be32(const u8 *p){return ((u32)p[0]<<24)|((u32)p[1]<<16)|((u32)p[2]<<8)|p[3];}
static u32 le32(const void *a){const u8 *p=a;return p[0]|((u32)p[1]<<8)|((u32)p[2]<<16)|((u32)p[3]<<24);}
static void word(void *a,u32 v){u8*p=a;p[0]=v;p[1]=v>>8;p[2]=v>>16;p[3]=v>>24;}
static u32 pattern(u32 address,u32 seed){return (address*29+seed*11+0x5a)&255;}
static u32 scalar(u32 offset,u32 n,u32 seed){u32 v=0,i;for(i=0;i<n;i++)v=(v<<8)|pattern(offset+i,seed);return v;}
static void *point(u32 t){
 if(!t)return (void*)0;
 if(t==0x50000)return &roots[0];if(t==0x50100)return &roots[1];
 if(t==0x51000)return &headers[0];if(t==0x51100)return &headers[1];
 if(t==0x60000)return &desc[0][0];if(t==0x61000)return &desc[1][0];
 if(t==0x70000)return &gates[0][0];if(t==0x70100)return &gates[1][0];
 if(t>=0x80000&&t<0xc0200)return opaque+(t-0x80000);
 failed=1;return (void*)0;
}
static u32 token(const void *a){u32 v=(u32)a;
 if(!a)return 0;
 if(a==&roots[0])return 0x50000;if(a==&roots[1])return 0x50100;
 if(a==&headers[0])return 0x51000;if(a==&headers[1])return 0x51100;
 if(a==&desc[0][0])return 0x60000;if(a==&desc[1][0])return 0x61000;
 if(a==&gates[0][0])return 0x70000;if(a==&gates[1][0])return 0x70100;
 if(v>=(u32)opaque&&v<(u32)(opaque+sizeof(opaque)))return 0x80000+v-(u32)opaque;
 failed=2;return 0;
}
static void check(u32 v){if(be32(expected_calls)!=v)failed=3;expected_calls+=4;}
static void snapshot(void){u32 i;
 check(token((void*)D_800C3668[slot]));check(token(D_800C3A50[slot]));check(token(D_800C3958[slot]));
 check(token(D_800C35C8[slot]));check(token(D_800C35D0[slot]));check(token(D_800C35D8[slot]));check(token(D_800C35E0[slot]));
 check(token(D_800C3D50));for(i=0;i<4;i++)check(token(D_800C3960[slot][i]));check(headers[0].activeCount);
}
void func_10004074(void *arg){u32 t=token(arg);ordinal++;check(t);snapshot();
 if(ordinal==1){
  if(mode==1)headers[0].activeCount=0;
  else if(mode==2)D_800C3A50[slot]=&desc[1][0];
  else if(mode==3)D_800C35C8[slot]=gates[1];
  else if(mode==4)headers[0].activeCount=3;
  else if(mode==5)D_800C3668[slot]=(s32)&roots[1];
  else if(mode==6)D_800C3D50=point(0xc0100);
  else if(mode==8){D_800C35D0[slot]=point(0x83100);D_800C35D8[slot]=point(0x84100);D_800C35E0[slot]=point(0x85100);}
  else if(mode==9){headers[0].activeCount=1;gates[0][1]=0;}
 }
 if(mode==10&&t==0x90000+slot*0x10000)headers[0].activeCount=0;
 if(mode==11&&t==0x90000+slot*0x10000)D_800C3960[slot][1]=point(0x9f000);
}
static u32 hash;
static void add(u32 value){hash=(hash^value)*16777619U;}
static u32 digest(void){u32 i,j,k;hash=2166136261U;
 for(i=0;i<2;i++)add(token((void*)D_800C3668[i]));
 for(i=0;i<2;i++)add(token(D_800C3A50[i]));for(i=0;i<2;i++)add(token(D_800C3958[i]));
 for(i=0;i<2;i++)add(token(D_800C35C8[i]));for(i=0;i<2;i++)add(token(D_800C35D0[i]));
 for(i=0;i<2;i++)add(token(D_800C35D8[i]));for(i=0;i<2;i++)add(token(D_800C35E0[i]));add(token(D_800C3D50));
 for(i=0;i<2;i++)for(j=0;j<30;j++)add(token(D_800C3960[i][j]));
 for(i=0;i<2;i++){add(headers[i].activeCount);add(headers[i].fallbackCount);add(headers[i].preferredCount);add(headers[i].auxiliaryCount);}
 for(i=0;i<2;i++){add(token(roots[i].data));add(roots[i].bytes);}
 for(i=0;i<2;i++)for(j=0;j<32;j++){
  add(le32(&desc[i][j].duration));add(token(desc[i][j].items));add(token(desc[i][j].scratch));
  for(k=0;k<48;k++)add(desc[i][j].pad08[k]);for(k=0;k<4;k++)add(desc[i][j].pad3C[k]);
 }
 for(i=0;i<2;i++)for(j=0;j<32;j++)add(gates[i][j]);return hash;
}
static void initialize(const u8 *row){u32 i,j,k,n=be32(row+4),pat=be32(row+8),seed=be32(row+16),root=be32(row+20),nulls=be32(row+24),gate;
 slot=be32(row);mode=be32(row+12);ordinal=failed=0;
 for(i=0;i<2;i++){
  headers[i].activeCount=i?2:n;headers[i].fallbackCount=scalar(i*256+2,2,seed);
  headers[i].preferredCount=scalar(i*256+4,2,seed);headers[i].auxiliaryCount=scalar(i*256+6,2,seed);
  roots[i].data=point(0x51000+i*256);roots[i].bytes=scalar(i*256+4,4,seed);
  for(j=0;j<32;j++){
   gate=pat==0?0:pat==1?1:pat==2?(j&1):pat==3?65535:pat==4?(j==0):(j==n-1);
   gates[i][j]=i?(j%3==0):gate;
   word(&desc[i][j].duration,scalar(i*4096+j*64,4,seed));
   desc[i][j].items=point(nulls&&j%2==0?0:0x80000+i*4096+j*256);
   desc[i][j].scratch=point(nulls&&j%2?0:0x90000+i*4096+j*256);
   for(k=0;k<48;k++)desc[i][j].pad08[k]=pattern(i*4096+j*64+8+k,seed);
   for(k=0;k<4;k++)desc[i][j].pad3C[k]=pattern(i*4096+j*64+60+k,seed);
  }
  D_800C3668[i]=root?(s32)&roots[0]:0;D_800C3A50[i]=desc[0];D_800C3958[i]=point(0x82000);
  D_800C35C8[i]=gates[0];D_800C35D0[i]=point(0x83000);D_800C35D8[i]=point(0x84000);D_800C35E0[i]=point(0x85000);
  for(j=0;j<30;j++)D_800C3960[i][j]=point(nulls&&j%2?0:0x90000+i*0x10000+j*256);
 }
 D_800C3D50=point(nulls?0:0xc0000);
}
s32 run_cases(void){const u8 *row=fixture_data;u32 count,expected_hash;
 while(row<fixture_end){count=be32(row+28);expected_hash=be32(row+32);expected_calls=row+36;
  initialize(row);invoke_cleanup((s32)slot);
  if(ordinal!=count||failed)return 1;if(digest()!=expected_hash||failed)return 2;
  if(expected_calls!=row+36+count*56)return 3;row=expected_calls;
 }return row==fixture_end?0:4;
}
'''
def assembly(data,label):
    path=p.O/(label+'.S');path.write_bytes(('.section .rodata\n.balign 4\n.globl fixture_data\nfixture_data:\n.incbin "'+data.relative_to(p.R).as_posix()+'"\n.globl fixture_end\nfixture_end:\n.text\n.globl _start\n_start:\n andl $-16,%esp\n call run_cases\n movl %eax,%ebx\n movl $1,%eax\n int $0x80\n.section .note.GNU-stack,"",@progbits\n').encode());return path
def command(opt):return native_command(opt)+['-fstrict-aliasing','-fno-builtin']
def execute(label,body,asm,opt='-O2',negative=False):
    src=p.O/(label+'.c');src.write_bytes((sdk.HEADER+body+PROBE+DRIVER).encode());binary=p.O/label
    q=p.subprocess.run(command(opt)+[str(src),str(asm),'-o',str(binary)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-compile.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and not q.stderr,(label,q.stderr[-2500:])
    q=p.subprocess.run([str(binary)],cwd=p.R,capture_output=True);(p.O/(label+'-run.bin')).write_bytes(q.stdout+q.stderr)
    assert q.returncode!=0 if negative else q.returncode==0,(label,q.returncode,q.stderr);return dict(label=label,exit=q.returncode)
def main():
    data,cases=fixture_rows();asm=assembly(data,'native-rows');body=sdk.body()
    rows=[execute('native-'+opt[1:],body,asm,opt) for opt in ('-O0','-O2','-O3')]
    paths=[]
    for name,text in [('target',sdk.HEADER+body),('probe',sdk.HEADER+PROBE),('driver',sdk.HEADER+DRIVER)]:
        path=p.O/('native-lto-'+name+'.c');path.write_bytes(text.encode());paths.append(str(path))
    q=p.subprocess.run(command('-O3')+['-flto',*paths,str(asm),'-o',str(p.O/'native-lto')],cwd=p.R,capture_output=True,text=True);(p.O/'native-lto-compile.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and not q.stderr,q.stderr[-2500:]
    q=p.subprocess.run([str(p.O/'native-lto')],cwd=p.R,capture_output=True);(p.O/'native-lto-run.bin').write_bytes(q.stdout+q.stderr);assert q.returncode==0,('LTO',q.returncode,q.stderr)
    controls=[]
    specs=[('root_gate','D_800C3668[slot] != 0','D_800C3668[slot] == 0'),('nonzero_gate','D_800C35C8[slot][i] != 0','D_800C35C8[slot][i] == 0'),('scratch_field','D_800C3A50[slot][i].scratch','D_800C3A50[slot][i].items'),('count_reload','                count = header->activeCount;','                count = 0;'),('late_clear','        D_800C35E0[slot] = NULL;','        D_800C35E0[slot] = (u8 **)1;'),('root_clear','        D_800C3668[slot] = 0;','        D_800C3668[slot] = 1;')]
    for label,old,new in specs:
        assert body.count(old)==1,(label,body.count(old));controls.append(execute('native-control-'+label,body.replace(old,new),asm,negative=True))
    bad=p.O/'native-wrong-signature.c';bad.write_bytes((sdk.HEADER+sdk.PROTO+'s32 (*wrong)(s32)=func_1501E540;\n').encode());q=p.subprocess.run(command('-O2')+['-c',str(bad),'-o',str(bad.with_suffix('.o'))],cwd=p.R,capture_output=True,text=True);(p.O/'native-wrong-signature.log').write_bytes((q.stdout+q.stderr).encode());assert q.returncode!=0 and 'incompatible' in q.stderr
    report=dict(function=p.FN,cases_per_profile=len(cases),native_executions=3*len(cases),separate_TU_LTO_cases=len(cases),results=rows,controls=controls,wrong_return_signature_rejected=True,typed_native32_and_strict_aliasing_trapping_UBSan=True,slot_bounds=[0,1],row_capacity=30,explicit_endian_scalar_and_pointer_normalization=True,all_call_arguments_and_publication_snapshots_match=True,typed_state_and_record_padding_hashes_match=True,guest_only_incoming_home_stress_excluded=True,real_heap_deallocation_not_claimed=True,fixture_bytes=data.stat().st_size,source_installed=False,matching_credit=0)
    (p.O/'native-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
