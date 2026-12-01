"""Execute actual selected C on SDK32 layouts; typed providers and ISA-checked rows."""
import hashlib,json,resource,subprocess
from tools.experiments import game_timed_point_effect_15156b54_compile as r
from tools.experiments import game_timed_point_effect_15156b54_packet as target_packet
from tools.tests import game_timed_point_effect_15156b54_guest as g
from tools.tests.test_game_projected_packet_draw import native_command
from tools.tests.test_game_random_curve_record import START
HEADER=r'''#include <ultra64.h>
#include "structs.h"
#include <string.h>
void *memcpy(void*d,const void*s,size_t n){u8*a=d;const u8*b=s;size_t i;for(i=0;i<n;i++)a[i]=b[i];return d;}
'''
PROVIDERS=r'''
ResourceEffectPoint15156B54 D_800DCA30[3][10];s32 D_800BE9E4;
typedef char ABI[(sizeof(void*)==4&&sizeof(Header)==6&&sizeof(Header2)==12&&sizeof(ResourceEffectPoint15156B54)==16&&__builtin_offsetof(Header,pad5)==5)?1:-1];
typedef struct {u32 kind,v[16];} Call;
typedef struct {s32 timer,minimum,maximum,zero;u32 ticks,rng[5],mutation,seed,calls;Call call[7];u8 owner[64];u32 table[120],wantedTicks;} Row;
static struct {u8 retained[40];s16 range[3];u8 tail[18];} ownerStorage;
static u8 *const owner=(u8*)&ownerStorage;
static const Row *item;static u32 error,ordinal,randomOrdinal;
static void put16(u8*p,u16 v){__builtin_memcpy(p,&v,2);}
static f32 real(u32 v){f32 f;__builtin_memcpy(&f,&v,4);return f;}
static void mutate(u32 kind,u32 random){
 ResourceEffectPoint15156B54 *p=&D_800DCA30[item->rng[0]%3][item->rng[1]%10];
 if(kind==1&&(item->mutation&1)){p->x=-40.5f;p->y=52.25f;p->z=6.75f;owner[0xC]=0xFE;owner[1]=0x81;}
 if(kind==0&&random==2&&(item->mutation&2)){p->x=99.25f;p->y=-105.75f;p->z=7.5f;put16(owner+0x28,32768);put16(owner+0x2A,32767);D_800BE9E4=(s32)0x80000000u;}
 if(kind==2&&(item->mutation&4)){put16(owner+0x28,65535);put16(owner+0x2A,65534);}
 if(kind==0&&random==3&&(item->mutation&8)){owner[0xC]=0xD7;owner[1]=0xF1;}
}
static const Call *next(u32 kind){if(ordinal>=item->calls){error=1;return &item->call[0];}if(item->call[ordinal].kind!=kind)error=2;return &item->call[ordinal++];}
s32 func_150ADA20(void){u32 v;next(0);mutate(0,randomOrdinal);v=item->rng[randomOrdinal%5];randomOrdinal++;return (s32)v;}
s32 func_15156D24(ResourceEffectPoint15156B54 *p,s32 id){const Call*c=next(1);if(p!=&D_800DCA30[c->v[0]/10][c->v[0]%10]||id!=(s32)c->v[1])error=3;mutate(1,0);return (s32)0xDEADBEEFu;}
struct225 *func_151602C0(Header*h,Header2*p,s32 size,s32 a3,s32 a4,s32 a5,u8 a6,u8 a7,s32 a8,u8 a9,s32 a10){
 const Call*c=next(2);u32 i,v[16]={(u8)h->unk0,(u8)h->unk1,(u16)h->unk2,(u8)h->unk4,(u32)p->unk0,(u32)p->unk4,(u32)p->unk8,(u32)size,(u32)a3,(u32)a4,(u32)a5,a6,a7,(u32)a8,a9,(u32)a10};
 /* Physical passthrough of h->pad5 is qualified by guest execution, not by reading an indeterminate native local. */
 for(i=0;i<16;i++)if(v[i]!=c->v[i])error=4;mutate(2,0);return (struct225*)0x50000u;
}
'''
HARNESS=r'''
static int equal(const void*a,const void*b,u32 n){const u8*x=a,*y=b;u32 i;for(i=0;i<n;i++)if(x[i]!=y[i])return 0;return 1;}
static int difference(u32 row,u32 which,const void*a,const void*b,u32 n){const u8*x=a,*y=b;u32 i,report[5],call=4;for(i=0;i<n;i++)if(x[i]!=y[i])break;report[0]=row;report[1]=which;report[2]=i;report[3]=x[i];report[4]=y[i];__asm__ volatile("int $0x80":"+a"(call):"b"(1),"c"(report),"d"(20):"memory");return 2;}
int run(void){u32 k,i,j;ResourceEffectPoint15156B54*p;
 for(k=0;k<sizeof(rows)/sizeof(rows[0]);k++){
  item=&rows[k];for(i=0;i<64;i++)owner[i]=(u8)(i*29+item->seed*37+91);
  for(i=0;i<120;i++){u32 v=0;for(j=0;j<4;j++)v=(v<<8)|(u8)((i*4+j)*29+item->seed*37+91);__builtin_memcpy((u8*)D_800DCA30+4*i,&v,4);}
  for(i=0;i<30;i++){p=&D_800DCA30[i/10][i%10];p->x=12.75f+i;p->y=-26.5f-i;p->z=31.875f+i;}
  p=&D_800DCA30[item->rng[0]%3][item->rng[1]%10];
  if(item->zero>=0){f32 zero=real(item->zero>=3?0x80000000u:0);if(item->zero%3==0)p->x=zero;else if(item->zero%3==1)p->y=zero;else p->z=zero;}
  put16(owner+0x28,(u16)item->minimum);put16(owner+0x2A,(u16)item->maximum);put16(owner+0x2C,(u16)item->timer);
  owner[0xC]=0xE1;owner[1]=0x87;D_800BE9E4=(s32)item->ticks;error=ordinal=randomOrdinal=0;
  func_15156B54(owner);
  if(error||ordinal!=item->calls)return 1;
  if(!equal(owner,item->owner,64))return difference(k,0,owner,item->owner,64);
  if(!equal(D_800DCA30,item->table,480))return difference(k,1,D_800DCA30,item->table,480);
  if((u32)D_800BE9E4!=item->wantedTicks)return difference(k,2,&D_800BE9E4,&item->wantedTicks,4);
 }
 return 0;
}
'''
def main():
    target_packet.prepare()
    text=(target_packet.ROOT/target_packet.MANIFEST['source']).read_text()if target_packet.installed()else(r.O/'selected-source.c').read_text();body=text[text.index('void func_15156B54(u8 *owner) {'):];body=body[:body.index('\n}')+2]
    rows=[];count=0
    for c in g.corpus():
        initial=g.fixture(c);expected,calls,broken=g.reference(initial,c);assert not broken
        original=g.Oracle(g.truth(),initial,c).run();assert original.observed==calls and g.public(original.memory)==g.public(expected)
        encoded=[]
        for call in calls:
            target,args=call[:2]
            if target==g.RNG:kind,values=0,[]
            elif target==g.POINT:kind,values=1,[(args[0]-g.TABLE)//16,args[1]]
            else:
                kind=2;header,position=call[2:];values=[*header[:2],int.from_bytes(bytes(header[2:4]),'big'),header[4],*position,*args[2:]]
                assert len(values)==16
            encoded.append('{'+str(kind)+',{'+','.join('0x%Xu'%g.u32(x)for x in values)+'}}')
        owner=bytearray(expected[g.OWNER+i]for i in range(64))
        for off in(0x28,0x2A,0x2C):owner[off:off+2]=owner[off:off+2][::-1]
        table=[g.get(expected,g.TABLE+4*i)for i in range(120)]
        row='{'+','.join(map(str,(g.s16(c.timer),c.minimum,c.maximum,c.zero)))+','+hex(g.u32(c.ticks))+'u,{'+','.join(hex(x)+'u'for x in c.rng)+'},'
        row+=','.join(map(str,(c.mutation,c.seed,len(calls))))+',{'+','.join(encoded)+'},{'+','.join(str(x)for x in owner)+'},{'+','.join(hex(x)+'u'for x in table)+'},'+hex(g.get(expected,g.TICKS))+'u}'
        rows.append(row);count+=1
    table='static const Row rows[]={\n'+',\n'.join(rows)+'\n};\n'
    variants=[('selected-'+opt[1:],body,opt,True)for opt in('-O0','-O2','-O3')]
    for label,old,new in(
        ('wrong-expiry-equality','*(s16 *)(owner + 0x2C) < 0','*(s16 *)(owner + 0x2C) <= 0'),
        ('signed-random-group','(u32)func_150ADA20() % 3','func_150ADA20() % 3'),
        ('wrong-group-row','row = D_800DCA30[group];','row = D_800DCA30[(group + 1) % 3];'),
        ('wrong-coordinate','x = point->x;','x = point->y;'),
        ('wrong-owner-byte','owner[0xC]','owner[0xD]'),
        ('wrong-timer-minimum','+ range[0]','+ range[1]')):
        assert old in body,label;variants.append((label,body.replace(old,new),'-O2',False))
    captures='''            x = point->x;
            y = point->y;
            z = point->z;
'''
    assert body.count(captures)==1
    early=body.replace(captures,'').replace('            header.unk0 = 3;',captures+'            header.unk0 = 3;')
    variants.append(('coordinates-before-third-RNG',early,'-O2',False));results=[]
    for label,b,opt,valid in variants:
        path=r.O/('replay-native-'+label+'.c');exe=path.with_suffix('')
        path.write_text(HEADER+'\n'+r.DECL+'\n'+PROVIDERS+'\n'+b+'\n'+table+'\n'+HARNESS+'\n'+START)
        q=subprocess.run(native_command(opt)+['-mstackrealign','-fstrict-aliasing','-fno-inline','-fno-builtin','-o',str(exe),str(path)],cwd=r.R,capture_output=True,text=True)
        (r.O/('replay-native-'+label+'.compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stderr[-3000:])
        def disable_core():resource.setrlimit(resource.RLIMIT_CORE,(0,0))
        q=subprocess.run([str(exe)],cwd=r.R,capture_output=True,timeout=10,preexec_fn=disable_core)
        assert(q.returncode==0)==valid,(label,q.returncode,q.stdout.hex(),q.stderr)
        results.append(dict(name=label,profile=opt,expected_pass=valid,exit=q.returncode))
    report=dict(function=r.FN,cases_per_profile=count,profiles=3,executions=3*count,effective_source_controls=7,
        SDK32_layout_assertions=True,actual_C_body_SHA256=hashlib.sha256(body.encode()).hexdigest(),
        all480_table_bytes_and64_owner_bytes_checked=True,all_native_expectations_rechecked_against_original_ISA=True,
        RNG_order_and_typed_provider_arguments_checked=True,UBSan_strict_aliasing_no_inline=True,
        opaque_native_local_not_read=True,opaque_sixth_byte_qualified_by_guest=True,results=results,source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-semantic-native-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
