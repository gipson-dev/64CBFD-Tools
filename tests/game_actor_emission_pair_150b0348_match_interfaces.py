"""Exact SDK32 packet layouts, three root lanes and actual caller return use."""
from tools.tests.game_actor_emission_pair_150b0348_match_native import *
def main():
    dest=O/'interfaces-v12.json';assert not dest.exists();inv=json.loads((O/'inventory-v3.json').read_bytes())
    assert len(inv['actual_direct_callers'])==1 and inv['actual_direct_callers'][0]['function']=='func_1507D754'
    assert not inv['unowned_literal_JALs']and not inv['exact_word_pointer_literals']
    root,_,_=prepare();at=root.index('void '+FN+'(u8 *actor');header=root[:at];signature=root[at:root.index('{',at)].strip()
    emission=dict(count=0,countRange=2,kind=4,retained05=5,field06=6,header=8,field0C=12,
        field10=16,field12=18,field14=20,field18=24,field1C=28,field1D=29,field1E=30,field1F=31,
        field20=32,field21=33,field22=34,field23=35,field24=36,field25=37,field26=38,field28=40,field2A=42,
        field2C=44,field30=48,field34=52,position=56,field44=68,field46=70,field48=72,field4A=74,
        field4C=76,field50=80,field54=84,field58=88,flags=92,field60=96,field61=97,field62=98,field63=99,field64=100,retained65=101,payloadValue=104)
    burst=dict(count=0,countRange=4,position=8,angle=20,angleRange=22,pitch=24,pitchRange=26,speed=28,speedRange=32,
        vertical=36,verticalRange=40,lifetime=44,lifetimeRange=46,scale=48,scaleRange=52,spread=56)
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(f32)==4','sizeof(u8)==1','sizeof(struct17)==12',
        'sizeof(ActorEmission150B0348)==108','sizeof(ActorBurst150B0348)==60',
        'sizeof(D_8009F790)==20','sizeof(D_8009F7A4)==20']
    for typ,fields in(('ActorEmission150B0348',emission),('ActorBurst150B0348',burst)):
        pins+=['((u32)&(('+typ+'*)0)->'+name+')=='+str(off)for name,off in fields.items()]
    pins+=['((u32)&((struct17*)0)->'+name+')=='+str(off)for name,off in(('unk0',0),('unk4',4),('unk8',8))]
    positive=header+'void(*volatile root)(u8*,u8,s32)=func_150B0348;\nvoid(*volatile emission)(ActorEmission150B0348*,u8,u8,s32)=func_15153634;\nvoid(*volatile burst)(ActorBurst150B0348*,s32*,f32*,s32,f32,u8,u8,s32)=func_15152190;\nvoid pins(void){\n'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    checks=dict(positive=positive,
        bad_emission_size=positive.replace('sizeof(ActorEmission150B0348)==108','sizeof(ActorEmission150B0348)==104'),
        bad_burst_size=positive.replace('sizeof(ActorBurst150B0348)==60','sizeof(ActorBurst150B0348)==56'),
        bad_resource_extent=positive.replace('sizeof(D_8009F790)==20','sizeof(D_8009F790)==16'),
        bad_position=positive.replace(')->position)==56',')->position)==52'),
        bad_root_return=header+signature.replace('void '+FN,'s32 '+FN,1)+'{return 0;}\n',
        bad_root_priority=header+signature.replace('u8 priority','f64 priority',1)+'{}\n',
        bad_root_arity=header+'void probe(void){func_150B0348(0,0);}\n',
        bad_emission_priority=header+'void func_15153634(ActorEmission150B0348*,u8,f64,s32);\n',
        bad_emission_context=header+'void func_15153634(ActorEmission150B0348*,u8,u8,f32);\n',
        bad_burst_height=header+'void func_15152190(ActorBurst150B0348*,s32*,f32*,s32,f64,u8,u8,s32);\n',
        bad_resource_element=header+'void func_15152190(ActorBurst150B0348*,s16*,f32*,s32,f32,u8,u8,s32);\n',
        bad_burst_context=header+'void func_15152190(ActorBurst150B0348*,s32*,f32*,s32,f32,u8,u8,f64);\n')
    assert checks['bad_position']!=positive
    command=json.loads((O/'baseline-v2-commands.json').read_bytes())['executed_raw_stages'][1];cc=command[:command.index('-o')];rows=[]
    for compiler,flags,cwd in(('ido',cc,C),('native',native_command('-O2')+['-c'],R)):
        for name,text in checks.items():
            p=O/('abi-v12-'+compiler+'-'+name+'.c');obj=p.with_suffix('.o');assert not p.exists()and not obj.exists();p.write_text(text)
            q=subprocess.run(flags+['-o',obj.relative_to(cwd).as_posix(),p.relative_to(cwd).as_posix()],cwd=cwd,capture_output=True,text=True)
            p.with_suffix('.log').write_text(q.stdout+q.stderr);assert(q.returncode==0)if name=='positive'else(q.returncode!=0),(compiler,name,q.stdout+q.stderr)
            if name=='positive'and compiler=='native':assert not(q.stdout or q.stderr),q.stderr
            rows.append(dict(compiler=compiler,case=name,exit=q.returncode))
    ws=struct.unpack('>177I',(O/'original-target.bin').read_bytes())
    assert ws[2:5]==(0xafa400e0,0xafa500e4,0xafa600e8)
    priority=[i for i,w in enumerate(ws)if w>>26==36 and w>>21&31==29 and w&65535==231];assert priority==[105,150],priority
    caller=struct.unpack('>252I',(O/'inventory-v3/func_1507D754.bin').read_bytes())
    assert inv['actual_direct_callers'][0]['call_index']==43 and caller[41:47]==(0x02002025,0x240500ff,0x0d42c0d2,0x24060001,0x100000c5,0x00001025)
    assert 0x1507d754+4*45+4+4*0xc5==0x1507db20
    result=dict(passed=True,SDK_layout_pins=len(pins),effective_ABI_rejects=(len(checks)-1)*2,compiles=rows,
        root_minimum_API='void(u8*,u8,s32)',all_three_incoming_homes_and_both_priority_reloads_checked=True,
        original252_word_caller_site43_actor_priority255_context1_and_ignored_root_return_qualified=True,
        original_parent_return_forced0=True,both_service_signatures_and_five_entry_table_extents_qualified=True,
        full_caller_and_both_provider_transitive_bodies_not_executed_here=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='compiles'}),flush=True)
if __name__=='__main__':main()
