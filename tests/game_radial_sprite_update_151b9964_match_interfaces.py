"""Verify complete raw owner neighbors and actual SDK provider/layout types."""
from tools.experiments.game_radial_sprite_update_151b9964_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
from tools.tests.test_game_projected_packet_draw import native_command
import os

def main():
    dest=O/'owner-sdk-v73.json';assert not dest.exists()
    selected=O/'candidate-v72.c';raw=O/'candidate-v72-owner.o';old=O/'baseline-v2-owner.o'
    assert same_functions(old,raw,(FN,))==3
    assert normalized_pools(old)==normalized_pools(raw)
    assert sha(B/'conker/retail_word_patches.us.csv')==sha(C/'retail_word_patches.us.csv')
    text=selected.read_text();a=text.index('typedef struct {');z=text.index('/* Animate the sprite')
    prefix='#include <ultra64.h>\n#include "structs.h"\n'+text[a:z]
    providers={
      'func_15048A40':B/'conker/src/game_75E60.c',
      'func_150489B0':B/'conker/src/game_75E60.c',
      'func_15171D4C':B/'conker/src/game/generated_19F150.c',
    }
    declarations='\n'.join(definition(p.read_text(),name).split('{',1)[0].strip()+';' for name,p in providers.items())
    import re
    header=(B/'conker/include/functions.h').read_text()
    sound=re.findall(r'^u16 func_10010F88\([^;]+;',header,re.M)
    assert len(sound)==1
    declarations+='\n'+sound[0]

    fields=dict(kind=0,owner=1,view=12,textureAddress=16,renderSettings=20,orientation=24,
                phase=28,rate=30,x=32,y=34,z=36,velocityX=38,velocityZ=40,radius=42,
                fractionX=44,fractionZ=45,fractionY=46,callbackIndex=47,velocityY=48,
                accelerationY=50,width=52,height=54,remaining=56,fadeStep=58,randomByte=59,
                red=60,green=61,blue=62,alpha=63)
    pins=['sizeof(void*)==4','sizeof(s32)==4','sizeof(u32)==4','sizeof(s16)==2',
          'sizeof(f32)==4','sizeof(RadialSprite1E6B40)==64']
    pins+=['((u32)&((RadialSprite1E6B40*)0)->%s)==%d'%(n,v)for n,v in fields.items()]
    pins+=['sizeof(SpriteFrameState)==184']
    pins+=['((u32)&((SpriteFrameState*)0)->%s)==%d'%(name,offset)for name,offset in dict(phase=152,speed=154,flags=168,textureIndex=176,callbackIndex=178).items()]

    checks='\nvoid pins(void){'+''.join('switch(0){case 0:case (('+p+')?1:0):break;}\n'for p in pins)+'}\n'
    common=prefix+definition(text,FN)+'\n'+declarations+'\n'
    actual_table=(O/'actual-callback-interface-v72.h').read_text().split('extern ',1)[1]
    common+='extern '+actual_table+'\nvoid bind_callback(void){D_8008C9C8[0]=func_151B9964;}\n'

    cases={'positive':common+checks,
           'bad_trig_angle_word':common+'\nf32 func_15048A40(s32);\n',
           'bad_trig_double_return':common+'\nf64 func_150489B0(u8);\n',
           'bad_clock_int':common+'\nextern int D_800BE9E4;\n',
           'bad_quad_narrow_radius':common+'\nvoid func_15171D4C(f32,f32,f32,s16,u16,u8,f32,s16,s32,s32,s32,s32,u8,s32);\n',
           'bad_sound_word_return':common+'\nu32 func_10010F88(s32,u16,s16,u8,s32,s16,s16,s16,s16,s16);\n'}
    cases.update(bad_root_old_record=common+'\nvoid func_151B9964(struct102 *);\n',
                 bad_root_const_record=common+'\nvoid func_151B9964(const SpriteFrameState *);\n',
                 bad_root_word_return=common+'\ns32 func_151B9964(SpriteFrameState *);\n',
                 bad_registry_old_record=common+'\nextern void (*D_8008C9C8[])(struct102 *);\n')
    for i,p in enumerate(pins):cases['bad_pin_%d'%i]=common+checks.replace(p,'('+p+')==0',1)
    cc=next(r for r in json.loads((O/'candidate-v72-commands.json').read_bytes())['executed_raw_stages']if r[0].endswith('/cc'))
    ido=cc[:cc.index('-o')];results=[]
    for label,flags,cwd in (('ido',ido,C),('native',native_command('-O2')+['-fno-builtin','-fmax-errors=2','-fno-diagnostics-show-caret','-c'],R)):
        for name,body in cases.items():
            p=O/('abi-v73-'+label+'-'+name+'.c');assert not p.exists();p.write_text(body);obj=p.with_suffix('.o')
            rel=lambda p:Path(os.path.relpath(p,cwd)).as_posix()
            q=subprocess.run(flags+['-o',rel(obj),rel(p)],cwd=cwd,capture_output=True,text=True)
            p.with_suffix('.log').write_text(q.stdout+q.stderr)
            assert (q.returncode==0)==(name=='positive'),(label,name,(q.stdout+q.stderr)[-2500:])
            if name=='positive':assert not(q.stdout or q.stderr),(q.stdout+q.stderr)[-2500:]
            results.append(dict(compiler=label,case=name,exit=q.returncode))
    row=dict(passed=True,whole_owner_functions=4,other_three_complete_raw_functions_and_relocations_fixed=True,
             pools_fixed=True,existing_guards_unchanged=True,SDK_pins=len(pins),
             effective_rejects=2*(len(cases)-1),actual_trig_quad_and_sound_provider_types=True,
             actual_callback_type_and_registry_assignment_qualified=True,
             raw_words=163,direct_words=110,different_words=53,frame=112,
             source_SHA256=sha(selected),raw_SHA256=sha(raw),compiles=results,
             source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='compiles'}),flush=True)

if __name__=='__main__':main()
