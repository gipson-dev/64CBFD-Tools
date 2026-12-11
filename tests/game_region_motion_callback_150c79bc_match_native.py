"""Execute the real SDK32 body with typed providers at O0/O2/O3 and UBSan."""
from tools.tests.game_region_motion_callback_150c79bc_match_guest import *
from tools.tests.game_region_motion_callback_150c79bc_match_interfaces import prefix,root
from tools.tests.test_game_projected_packet_draw import native_command

def fmt(vs):return ','.join('0x%XUL'%U(v)for v in vs)
def prepare():
    rows=[];excluded=0
    for original in corpus():
        c=replace(original,mutation=original.mutation&~96)
        if c.view>=4 or any(not math.isfinite(floating(v))or not -2147483648.<=floating(v)<2147483648. for v in c.xyz)or any(not math.isfinite(floating(v))or abs(floating(v))>100000. for v in c.trig):excluded+=1;continue
        final,calls,obs=reference(c,fixture(c));events=[]
        for(t,a),o in zip(calls,obs):
            o=(int(o[0]==CONTEXTS[1]),*o[1:]);events.append('{'+fmt((t,len(a)))+',{'+fmt(a+(0,)*(11-len(a)))+'},{'+fmt(o)+'}}')
        assert len(events)<=9;events+=['{0,0,{0},{0}}']*(9-len(events))
        result=observe(final,c);result=(int(result[0]==CONTEXTS[1]),*result[1:])
        rows.append('{'+fmt((c.view,c.flag,c.mutation,c.seed,len(calls)))+',{'+fmt(c.xyz)+'},{'+fmt(c.draws)+'},{'+fmt(c.trig)+'},{'+fmt(result)+'},{'+','.join(events)+'}}')
    text=r'''
struct Event{u32 target,count,args[11],state[10];};
struct Case{u32 view,flag,mutation,seed,count,xyz[3],draws[4],trig[2],final[10];struct Event events[9];};
static const struct Case cases[]={
'''+',\n'.join(rows)+r'''
};
static struct108 contexts[2][4],expected[2][4];
struct108*D_800DBFF0;s32 D_800887F4;f32 D_800A04D0,D_800A04D4;
static const struct Case*active;static u32 calls,draw,error;
static f32 fromBits(u32 u){union{u32 u;f32 f;}v;v.u=u;return v.f;}
static u32 toBits(f32 f){union{u32 u;f32 f;}v;v.f=f;return v.u;}
static void snapshot(u32*s){u32 i;s[0]=(D_800DBFF0==contexts[1]);s[1]=(u32)D_800887F4;s[2]=toBits(D_800A04D0);s[3]=toBits(D_800A04D4);for(i=0;i<2;i++){s[4+i*3]=toBits(contexts[i][active->view].unk2F8);s[5+i*3]=toBits(contexts[i][active->view].unk2FC);s[6+i*3]=toBits(contexts[i][active->view].unk300);}}
static void finish(u32 t,u32 n){u32 i,mask=active->mutation;struct108*p;
 if((mask&1UL)&&n==0){D_800DBFF0=contexts[1];for(i=0;i<2;i++){p=&contexts[i][active->view];p->unk2F8=12345.f;p->unk300=-23456.f;}}
 if((mask&2UL)&&(t==0x1000d96cUL||t==0x1000de1cUL))for(i=0;i<2;i++)contexts[i][active->view].unk2FC=n==1?1582.5f:2600.f;
 if((mask&4UL)&&t==0x150ada20UL){D_800A04D0=-2400.f+(f32)n;D_800A04D4=1800.f-(f32)n;}
 if((mask&8UL)&&(t==0x150489b0UL||t==0x15048a40UL)){D_800A04D0=-2410.f+(f32)n;D_800A04D4=1780.f-(f32)n;}
 if(mask&16UL)D_800887F4=(s32)(0x87650000UL+n);
 if((mask&128UL)&&t==0x150ada20UL)for(i=0;i<2;i++){p=&contexts[i][active->view];p->unk2F8=99.f;p->unk2FC=9000.f;p->unk300=-99.f;}
}
static void check(u32 t,u32 count,const u32*a){u32 i,state[10];const struct Event*e;if(calls>=active->count){error=1;return;}e=&active->events[calls];if(t!=e->target||count!=e->count)error=2;for(i=0;i<count;i++)if(a[i]!=e->args[i])error=3;snapshot(state);for(i=0;i<10;i++)if(state[i]!=e->state[i])error=4;finish(t,calls);calls++;}
void func_1000D96C(s32 a,s32 b,s32 c){u32 v[3]={(u32)a,(u32)b,(u32)c};check(0x1000d96cUL,3,v);}
void func_1000DE1C(s32 a,s32 b){u32 v[2]={(u32)a,(u32)b};check(0x1000de1cUL,2,v);}
s32 func_150ADA20(void){u32 value=active->draws[draw++];check(0x150ada20UL,0,(void*)0);return(s32)value;}
f32 func_150489B0(u8 a){u32 v[1]={a};f32 f=fromBits(active->trig[0]);check(0x150489b0UL,1,v);return f;}
f32 func_15048A40(u8 a){u32 v[1]={a};f32 f=fromBits(active->trig[1]);check(0x15048a40UL,1,v);return f;}
void func_15179FE0(u8 a,s16 b,s16 c,s16 d,s8 e,u16 f,u16 g,u8 h,u8 i,u8 j,s32 k){u32 v[11]={a,(u32)b,(u32)c,(u32)d,(u32)e,f,g,h,i,j,(u32)k};check(0x15179fe0UL,11,v);}
static int run(void){u32 n,i,j,state[10];u8*p=(u8*)contexts,*q=(u8*)expected;
 for(n=0;n<sizeof(cases)/sizeof(cases[0]);n++){
  active=&cases[n];calls=draw=error=0;D_800DBFF0=contexts[0];D_800887F4=(s32)active->flag;D_800A04D0=-2418.f;D_800A04D4=1775.f;
  for(i=0;i<sizeof(contexts);i++)p[i]=(u8)(i*17+active->seed*13+165);
  for(i=0;i<2;i++){struct108*c=&contexts[i][active->view];c->unk2F8=fromBits(active->xyz[0]);c->unk2FC=fromBits(active->xyz[1]);c->unk300=fromBits(active->xyz[2]);}
  for(i=0;i<sizeof(contexts);i++)q[i]=p[i];
  for(i=0;i<2;i++){struct108*c=&expected[i][active->view];c->unk2F8=fromBits(active->final[4+i*3]);c->unk2FC=fromBits(active->final[5+i*3]);c->unk300=fromBits(active->final[6+i*3]);}
  func_150C79BC((s32)active->view);if(error)return(int)(10+error);if(calls!=active->count)return 20;
  snapshot(state);for(i=0;i<10;i++)if(state[i]!=active->final[i])return 21;
  for(j=0;j<sizeof(contexts);j++)if(p[j]!=q[j])return 22;
 }
 return 0;
}
void _start(void){int result=run();__asm__ volatile("int $0x80"::"a"(1),"b"(result):"memory");__builtin_unreachable();}
'''
    return text,len(rows),excluded

def main():
    dest=O/'native-v30.json';assert not dest.exists()and json.loads((O/'guest-v28.json').read_bytes())['passed'];support,count,excluded=prepare();results=[]
    def run(label,body,opt):
        p=O/('native-v30-'+label+'.c');exe=p.with_suffix('.bin');assert not p.exists();p.write_text(prefix()+body+support)
        flags=native_command(opt)+['-fno-builtin','-fstrict-aliasing']+(['-flto']if opt!='-O0'else[])
        cmd=flags+['-o',str(exe),str(p)];q=subprocess.run(cmd,cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-3000:]
        q=subprocess.run([str(exe)],capture_output=True);assert not(q.stdout or q.stderr);return q.returncode
    for opt in('-O0','-O2','-O3'):code=run(opt[1:],root(),opt);assert code==0,(opt,code);results.append(dict(profile=opt,cases=count,exit=code))
    changes={'height_boundary':('>= -199','>= -198'),'outer_radius':('< 1440000','< 1440001'),'inner_radius':('< 810000','< 810001'),'probability':('< 8192U','< 8193U'),'enter_flag':('D_800887F4 = 1;','D_800887F4 = 2;'),'x_center':('+ 2418','+ 2417'),'sample_radius':('% 900','% 899'),'variant':('* 2)','* 1)'),'constructor_mode':('1200, 37, 10','1200, 36, 10')};killed=[]
    for name,(a,b)in changes.items():
        assert root().count(a)>=1;code=run('bad_'+name,root().replace(a,b,1),'-O2');assert code!=0,(name,'Wrong body accepted');killed.append(dict(name=name,exit=code))
    row=dict(passed=True,cases_per_profile=count,profiles=results,UBSan_trap_enabled=True,strict_aliasing_and_LTO_at_O2_O3=True,all_context_bytes_and_global_fields_calls_arguments_and_observations_verified=True,typed_provider_mutations_and_base_reload_verified=True,invalid_indices_or_float_to_word_casts_guest_only=excluded,incoming_and_outgoing_home_overwrites_guest_only=True,effective_wrong_bodies=killed,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
