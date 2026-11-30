from tools.experiments import game_resource_constructor_15157010_packet as target_packet
"""Actual SDK32 C, bounded allocation contracts and complete output-region digests."""
from dataclasses import replace
import json,subprocess
from tools.tests import game_resource_constructor_15157010_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
O=g.O;R=g.R
PTRS=(0x68,0x6C,0x74,0x78,0x104,0x108,0x10C,0x110,0x114)
WORDS=(0x18,0x1C,*range(0x7C,0xFC,4),0xFC,0x118,*PTRS)

def digest(mem,base,size,words=()):
    data=bytearray(mem[base+i]for i in range(size))
    for off in words:data[off:off+4]=g.read(mem,base+off).to_bytes(4,'little')
    value=2166136261
    for byte in data:value=((value^byte)*16777619)&0xFFFFFFFF
    return value

def main():
    target_packet.prepare()
    root=O/'replay-native';root.mkdir(exist_ok=True)
    live=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else (O/'qualified-source.c').read_text();start=live.index('s32 func_15157010(');body=live[start:live.index('\nvoid func_151571C4',start)];assert body==(O/'qualified-body.c').read_text()
    source=(O/'types.c').read_text()+'\n'+body.replace('func_15157010(','subject(')
    rows=[];original=g.streams()[0]
    cases=[c for c in g.cases()if not(c.alias or c.private or c.desc)and -2<=c.limit<=3 and c.extra<=0x100 and c.scale&0x7F800000!=0x7F800000]
    extras=[g.Case(records=n,limit=0)for n in(-3,0x7FFFFFFF)]
    for c in extras:g.check(original,c)
    cases.extend(extras)
    values=lambda xs:'{'+','.join('0x%xu'%(x&0xFFFFFFFF)for x in xs)+'}'
    for c in cases:
        initial=g.Machine(original,c).initial
        mem,calls,obs,result=g.reference(initial,c)
        inp=(c.flags,c.success,c.records,c.limit,c.selector,c.scale,c.value,c.extra,c.mode,c.owner,c.mutation,c.failure,c.seed)
        hashes=(digest(mem,g.NODE,0x200,WORDS if c.success else()),
            digest(mem,g.CHILD,0x400,(0x3E0,0x3E4)if c.success and c.mutation!=3 else()),
            digest(mem,g.ALT,0x400,(0x3E0,0x3E4)if c.success and c.mutation==3 else()),
            digest(mem,g.DESC,0x100,(8,12)))
        events=['{'+str(list(g.COUNTS).index(t))+','+values(a)+'}'for t,a in calls]
        assert len(events)<=12
        rows.append('{'+values(inp)+','+values(hashes)+','+hex(result)+'u,'+str(len(calls))+',{'+','.join(events)+'}}')
    text=r'''SOURCE
typedef union{u32 u;f32 f;}Bits;
_Static_assert(sizeof(void*)==4&&sizeof(long)==4&&sizeof(f32)==4,"SDK32");
typedef struct{u8 opaque00[0x68];u8*attached;u8*records;u8 count,pad71[3];u8*source;u8*transform;f32 matrix[2][4][4];s32 bufferRecords;u8 cleared,pad101[3];u8*buffers[4];u8*summary;s32 value118;u32 tail11c;}Layout;
_Static_assert(__builtin_offsetof(Layout,attached)==0x68&&__builtin_offsetof(Layout,matrix)==0x7c&&__builtin_offsetof(Layout,bufferRecords)==0xfc&&__builtin_offsetof(Layout,buffers)==0x104&&__builtin_offsetof(Layout,summary)==0x114&&__builtin_offsetof(Layout,value118)==0x118&&sizeof(Layout)==0x120,"resource fields");
struct Event{u32 target,args[7];};
static struct Row{u32 in[13],hash[4],result,count;struct Event events[12];}const rows[]={ROWS};
static u8 descriptor[256]__attribute__((aligned(16))),node[512]__attribute__((aligned(16))),child[1024]__attribute__((aligned(16))),alt[1024]__attribute__((aligned(16))),buffers[8][256]__attribute__((aligned(16))),summary[16],extra[128];
s32 D_80082FA0;static struct Row const*current;static u32 bad,calls,identCalls,bufferCalls;
static u32 ub(f32 f){Bits b;b.f=f;return b.u;}
static f32 fl(u32 u){Bits b;b.u=u;return b.f;}
static void wr(u8*p,u32 v){u32 i;for(i=0;i<4;i++)p[i]=(u8)(v>>(8*i));}
static u32 rd(u8 const*p){u32 i,v=0;for(i=0;i<4;i++)v|=(u32)p[i]<<(8*i);return v;}
static u32 actual(u32 p){
 if(p>=0x30000u&&p<0x30100u)return(u32)descriptor+p-0x30000u;
 if(p>=0x80000u&&p<0x80200u)return(u32)node+p-0x80000u;
 if(p>=0x50000u&&p<0x50400u)return(u32)child+p-0x50000u;
 if(p>=0x51000u&&p<0x51400u)return(u32)alt+p-0x51000u;
 if(p>=0x60000u&&p<0x60800u)return(u32)buffers+p-0x60000u;
 if(p>=0x70000u&&p<0x70010u)return(u32)summary+p-0x70000u;
 if(p>=0x31000u&&p<0x31080u)return(u32)extra+p-0x31000u;
 return p;
}
static u32 canonical(u32 p){
 static u32 const bases[]={0x30000,0x80000,0x50000,0x51000,0x60000,0x70000,0x31000};
 static u32 const sizes[]={256,512,1024,1024,2048,16,128};u32 i;
 if(!p)return 0;
 for(i=0;i<7;i++){u32 a=actual(bases[i]);if(p>=a&&p-a<sizes[i])return bases[i]+p-a;}
 bad=1;return p;
}
static void event(u32 target,u32 a0,u32 a1,u32 a2,u32 a3,u32 a4,u32 a5,u32 a6){
 static u32 const counts[]={6,3,7,1,6,1,0};u32 a[]={a0,a1,a2,a3,a4,a5,a6},i;
 if(calls>=current->count){bad=1;return;}
 if(target!=current->events[calls].target)bad=1;
 for(i=0;i<counts[target];i++)if(a[i]!=actual(current->events[calls].args[i]))bad=1;
 calls++;
}
void*func_15167A68(s32 kind,s32 owner,s32 size,s32 alignment,u8 mode,u8 flag){
 event(0,kind,owner,size,alignment,mode,flag,0);
 if(current->in[10])descriptor[4]^=0x55;
 return current->in[1]?node:0;
}
void*memcpy(void*dst,void const*src,size_t n){u32 i;event(1,(u32)dst,(u32)src,n,0,0,0,0);for(i=0;i<n;i++)((u8*)dst)[i]=((u8 const*)src)[i];return dst;}
s32 func_1503F62C(s32 kind,s32 selector,u8**records,u8*count,u8**source,u8**transform,u8**attached){
 event(2,kind,selector,(u32)records,(u32)count,(u32)source,(u32)transform,(u32)attached);
 *records=(u8*)buffers;*count=3;*source=extra;*transform=extra+16;*attached=child;return current->in[11]?1:0;
}
void guMtxIdentF(f32 matrix[4][4]){u32 i,j;event(3,(u32)matrix,0,0,0,0,0,0);for(i=0;i<4;i++)for(j=0;j<4;j++)matrix[i][j]=i==j?1.0f:0.0f;identCalls++;if(current->in[10]==3)wr(node+0x68,(u32)alt);}
s32 func_1503F5B8(u8*attached,s32 one,s32 selector,f32 scale,f32 zero,s32 flag){
 event(4,(u32)attached,one,selector,ub(scale),ub(zero),flag,0);
 if(current->in[10]){wr(node+0xfc,0xcafebabe);node[0x100]=0x77;wr(node+0x118,0xfedcba98);}return 0xabcd1234;
}
u8*func_1515D480(s32 n){event(5,n,0,0,0,0,0,0);bufferCalls++;if(current->in[10]==1&&bufferCalls==1)D_80082FA0=2;if(current->in[10]==2&&bufferCalls==2)D_80082FA0=-1;return current->in[11]&&bufferCalls==2?0:buffers[bufferCalls];}
u8*func_1515D440(void){event(6,0,0,0,0,0,0,0);return current->in[11]?0:summary;}
static void fill(u8*p,u32 n,u32 bias){u32 i;for(i=0;i<n;i++)p[i]=(u8)((i+bias)*29+current->in[12]*11+90);}
static u32 hash(u8 const*p,u32 n,u32 kind){u8 bytes[1024];u32 i,h=2166136261;static u32 const offsets[]={0x68,0x6c,0x74,0x78,0x104,0x108,0x10c,0x110,0x114};
 for(i=0;i<n;i++)bytes[i]=p[i];
 if(current->in[1]&&kind==0)for(i=0;i<9;i++)wr(bytes+offsets[i],canonical(rd(bytes+offsets[i])));
 if(current->in[1]&&((kind==1&&current->in[10]!=3)||(kind==2&&current->in[10]==3))){wr(bytes+0x3e0,canonical(rd(bytes+0x3e0)));wr(bytes+0x3e4,canonical(rd(bytes+0x3e4)));}
 for(i=0;i<n;i++)h=(h^bytes[i])*16777619u;return h;
}
static int run(void){u32 row,i,result;for(row=0;row<sizeof(rows)/sizeof(rows[0]);row++){
 current=&rows[row];bad=calls=identCalls=bufferCalls=0;
 fill(descriptor,256,0);fill(node,512,0x360);fill(child,1024,0);fill(alt,1024,0);fill((u8*)buffers,2048,0);fill(summary,16,0);fill(extra,128,0);
 descriptor[0]=current->in[0];wr(descriptor+8,0x10203+current->in[12]);wr(descriptor+12,0x7f0011+current->in[12]);D_80082FA0=(s32)current->in[3];
 result=subject((s32)descriptor,(s32)current->in[4],fl(current->in[5]),(s32)current->in[2],(s32)current->in[6],(s32)current->in[7],(u8)current->in[8],(s32)current->in[9]);
 if(bad||calls!=current->count||canonical(result)!=current->result)return 1;
 {u32 hashes[]={hash(node,512,0),hash(child,1024,1),hash(alt,1024,2),hash(descriptor,256,3)};for(i=0;i<4;i++)if(hashes[i]!=current->hash[i])return 1;}
 if(bad)return 1;
 }return 0;}
void __attribute__((force_align_arg_pointer))_start(void){int status=run();__asm__ volatile("int $0x80"::"a"(1),"b"(status));__builtin_unreachable();}
'''.replace('SOURCE',source).replace('ROWS',',\n'.join(rows))
    def run(src,label,opt):
        path=root/(label+'.c');path.write_text(src);exe=root/label
        p=subprocess.run(native_command(opt)+['-fno-inline','-fstrict-aliasing',str(path),'-o',str(exe)],cwd=R,capture_output=True,text=True)
        (root/(label+'-compile.txt')).write_text(p.stdout+p.stderr);assert p.returncode==0,p.stderr[-3000:]
        return subprocess.run([str(exe)],capture_output=True,timeout=20)
    profiles={}
    for opt in ('-O0','-O2','-O3'):
        p=run(text,'sdk32'+opt,opt);assert(p.returncode,p.stdout,p.stderr)==(0,b'',b''),(opt,p.returncode,p.stderr)
        profiles[opt]=len(rows)
    controls={'wrong-default-kind':('kind = 0x36','kind = 0x35'),
        'wrong-priority-mask':('flags & 0x80','flags & 0x40'),
        'wrong-copy-size':('0x58);','0x54);'),
        'wrong-clear-word':('cursor + 0x100','cursor + 0xFC'),
        'wrong-value-store':('node + 0x118','node + 0x11C'),
        'wrong-matrix-field':('+ 0x3E4)', '+ 0x3DC)'),
        'wrong-optional-gate':('bufferRecords != 0','bufferRecords == 0')}
    for label,(a,b)in controls.items():
        assert source.count(a)==1,(label,source.count(a));bad=source.replace(a,b)
        p=run(text.replace(source,bad),'control-'+label,'-O2');assert p.returncode==1,(label,p.returncode,p.stderr)
    report=dict(cases=len(rows),executions=len(rows)*3,profiles=profiles,
        actual_SDK32_C_and_asserted_resource_layout=True,
        whole_resource_child_alt_and_descriptor_digests=True,
        argument_and_call_order_checked=True,strict_alias_no_inline_UBSan=True,
        finite_disjoint_native_domain=True,guest_only_alias_incoming_home_and_wrap_cases_excluded=True,
        additional_guest_checked_native_cases=2,
        opaque_provider_contracts=True,effective_controls=list(controls),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-native.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report

if __name__=='__main__':main()
