"""SDK32 source replay against independently derived list/call-state vectors."""
from tools.tests.game_framebuffer_effect_traversal_1515fda0_match_guest import *
from tools.tests.test_game_projected_packet_draw import native_command

def node_id(p):return 0 if p==0 else NODES.index(p)+1

def signature(m,c,calls):
    values=[m[DEPTH],m[PAUSE],*(node_id(read(m,HEAD+416*i))for i in range(2))]
    for p in NODES:values += [node_id(read(m,p+8)),m[p+14],m[p+16]]
    values += [node_id(read(m,CURSORS+4*i))for i in range(6)]
    values += [len(calls)]
    for t,a in calls:
        values += [(QUERY0,QUERY1,*CALLBACKS).index(t),0 if t in (QUERY0,QUERY1)else node_id(a[0]),0 if t in (QUERY0,QUERY1)else c.framebuffer]
    h=2166136261
    for v in values:h=U((h^v)*16777619)
    return h

def harness():
    source=(O/'selected-source-v23.c').read_text();a=source.index('typedef struct FrameEffectNode1515FDA0');z=source.index('\nvoid *func_1515FF74',a);body=source[a:z]
    cases=[]
    for c in corpus():
        if c.framebuffer==5:continue  # no C claim about escaped guest stack homes
        want,calls=reference(fixture(c),c)
        row=[c.flags,c.index&255,c.pause,U(c.q0),U(c.q1),c.pattern,c.depth&255,c.mutation,c.framebuffer,signature(want,c,calls)]
        cases.append(row)
    text=r'''#include <ultra64.h>
BODY
FrameEffectList1515FDA0 D_800DCF20[2];
s8 D_800DD190;
void *D_800DD198[6];
u8 D_800C35EA;
static FrameEffectNode1515FDA0 nodes[4];
static u8 framebufferBytes[16];
static void *expectedFramebuffer;
static const u32 *input;
static u32 counts[5],trace[96],traceLength,error;
typedef char AssertPtr32[sizeof(void*)==4?1:-1];
typedef char AssertListStride[sizeof(FrameEffectList1515FDA0)==416?1:-1];
static u32 id(void *p){u32 i;if(p==0)return 0;for(i=0;i<4;i++)if(p==&nodes[i])return i+1;error=1;return 99;}
static void record(u32 t,FrameEffectNode1515FDA0 *node,void *framebuffer){
    if(traceLength>=32){error=2;return;}
    trace[3*traceLength]=t;trace[3*traceLength+1]=t<2?0:id(node);trace[3*traceLength+2]=t<2?0:input[8];traceLength++;counts[t]++;
    if(t>=2&&framebuffer!=expectedFramebuffer)error=3;
}
static void effect(u32 t,FrameEffectNode1515FDA0 *node){
    void **cursor;
    if(counts[t]!=1)return;
    if(D_800DD190<0||D_800DD190>=6){error=4;return;}
    cursor=&D_800DD198[D_800DD190];
    if(t>=2){
        switch(input[7]){
        case 1:node->next=&nodes[3];break;
        case 2:*cursor=0;break;
        case 3:D_800DD190=2;D_800DD198[2]=&nodes[3];break;
        case 4:D_800DCF20[1].head=&nodes[3];break;
        case 5:nodes[1].callbackIndex=2;nodes[1].flags=0;D_800C35EA=2;break;
        }
    }else if(t==0){
        if(input[7]==6)nodes[0].callbackIndex=2;
        else if(input[7]==7){D_800DD190=2;D_800DD198[2]=0;nodes[0].flags=0;D_800C35EA=1;}
    }
}
s32 __attribute__((noinline)) func_15181CC8(s32 arg){if(arg!=0)error=5;record(0,0,0);effect(0,&nodes[0]);return(s32)input[3];}
s32 __attribute__((noinline)) func_1517EF00(s32 arg){if(arg!=0)error=6;record(1,0,0);effect(1,&nodes[0]);return(s32)input[4];}
static void cb0(FrameEffectNode1515FDA0 *p,void *f){record(2,p,f);effect(2,p);}
static void cb1(FrameEffectNode1515FDA0 *p,void *f){record(3,p,f);effect(3,p);}
static void cb2(FrameEffectNode1515FDA0 *p,void *f){record(4,p,f);effect(4,p);}
void (*D_8008B0D8[])(FrameEffectNode1515FDA0*,void*)={cb0,cb1,cb2};
static u32 mix(u32 h,u32 v){return(h^v)*16777619u;}
static u32 signature(void){
    u32 h=2166136261u,i;
    h=mix(h,(u8)D_800DD190);h=mix(h,D_800C35EA);
    for(i=0;i<2;i++)h=mix(h,id(D_800DCF20[i].head));
    for(i=0;i<4;i++){h=mix(h,id(nodes[i].next));h=mix(h,nodes[i].flags);h=mix(h,(u8)nodes[i].callbackIndex);}
    for(i=0;i<6;i++)h=mix(h,id(D_800DD198[i]));
    h=mix(h,traceLength);for(i=0;i<3*traceLength;i++)h=mix(h,trace[i]);return h;
}
static const u32 vectors[][10]={ROWS};
static int run(void){
    u32 i,j;void *choices[5];
    for(i=0;i<sizeof(vectors)/sizeof(vectors[0]);i++){
        input=vectors[i];traceLength=error=0;
        for(j=0;j<5;j++)counts[j]=0;
        for(j=0;j<4;j++){nodes[j].next=0;nodes[j].flags=(u8[]){0,8,2,4}[j];nodes[j].callbackIndex=(s8[]){0,1,2,0}[j];}
        nodes[0].flags=input[0];nodes[0].callbackIndex=input[1];
        D_800DCF20[0].head=(input[5]==0||input[5]==3)?0:&nodes[0];
        D_800DCF20[1].head=input[5]==2?&nodes[2]:input[5]>=3?&nodes[0]:0;
        if(input[5]==2||input[5]==4)nodes[0].next=&nodes[1];
        D_800DD190=input[6];D_800C35EA=input[2];for(j=0;j<6;j++)D_800DD198[j]=0;
        choices[0]=framebufferBytes;choices[1]=&nodes[0];choices[2]=&D_800DD190;choices[3]=&D_800DCF20[0];choices[4]=D_800DD198;expectedFramebuffer=choices[input[8]];
        func_1515FDA0(expectedFramebuffer);
        if(error)return 10+error;
        if(signature()!=input[9])return 30;
    }
    return 0;
}
__attribute__((force_align_arg_pointer)) void _start(void){int r=run();__asm__ volatile("int $0x80"::"a"(1),"b"(r));__builtin_unreachable();}
'''
    return text.replace('BODY',body).replace('ROWS',',\n'.join('{'+','.join('0x%08Xu'%v for v in row)+'}'for row in cases)),len(cases)

def main():
    assert not(O/'native-progress-v26.json').exists();text,n=harness();profiles=[]
    def build_run(text,label,opt):
        src=O/(label+'.c');exe=O/label;assert not src.exists()and not exe.exists();src.write_text(text)
        command=native_command(opt)+['-fstrict-aliasing',str(src),'-o',str(exe)]
        q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
        q=subprocess.run([str(exe)],capture_output=True,timeout=30)
        row=dict(command=command,returncode=q.returncode,stdout=q.stdout.decode(),stderr=q.stderr.decode());(O/(label+'-result.json')).write_text(json.dumps(row,indent=2)+'\n');return row
    for opt in ('-O0','-O2','-O3'):
        d=build_run(text,'native-v26-'+opt[1:],opt);assert(d['returncode'],d['stdout'],d['stderr'])==(0,'',''),d;profiles.append(dict(profile=opt,cases=n))
    controls=[]
    for label,a,b in [('flag-clear','node->flags ^= 4;','node->flags ^= 2;'),('pause-exact-one','D_800C35EA == 1','D_800C35EA != 0'),('query-short-circuit','|| func_1517EF00(0) != 0','&& func_1517EF00(0) != 0'),('callback-index','D_8008B0D8[node->callbackIndex]','D_8008B0D8[0]')]:
        assert text.count(a)==1;d=build_run(text.replace(a,b),'native-control-v26-'+label,'-O2');assert d['returncode']==30 and not d['stderr'],d;controls.append(label)
    report=dict(passed=True,SDK32_profiles=profiles,executions=3*n,reference_vectors='guest_v24.reference, independently guest checked',all_flag_bytes_and_signed_sentinel_values=True,callback_query_mutations=True,UBSan_and_strict_aliasing=True,effective_controls=controls,escaped_guest_stack_home_or_out_of_bounds_C_claimed=False,actual_callback_implementation_emulated=False,source_SHA256=sha(O/'selected-source-v23.c'),source_installed=False,matching_credit=0)
    (O/'native-progress-v26.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)

if __name__=='__main__':main()
