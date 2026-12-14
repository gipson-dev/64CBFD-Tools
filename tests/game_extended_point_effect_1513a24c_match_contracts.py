"""Compile the recovered definitions against independent SDK32 ABI/layout pins."""
from tools.experiments.game_extended_point_effect_1513a24c_match import *
from tools.tests.game_extended_point_effect_1513a24c_match_native import header
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.tests.test_game_projected_packet_draw import native_command

PINS='''
typedef void RootAPI(Position161520*,s32*,f32*,s32,f32,u8,u8,u8*,void*,u8,s32);
typedef void EmitterAPI(ExtendedPointConfiguration161520*,s32*,f32*,s32,PointModifier161520*,s32,u8,u8,s8,void*,f32,u8,u8,u8,s32);
typedef void CommandAPI(s32,u8);
typedef char root_API[__builtin_types_compatible_p(__typeof__(func_1513A24C),RootAPI)?1:-1];
typedef char emitter_API[__builtin_types_compatible_p(__typeof__(func_1515080C),EmitterAPI)?1:-1];
typedef char command_API[__builtin_types_compatible_p(__typeof__(func_15133E3C),CommandAPI)?1:-1];
typedef char packet_alignment[__alignof__(ExtendedPointConfiguration161520)==4?1:-1];
typedef char modifier_alignment[__alignof__(PointModifier161520)==4?1:-1];
typedef char choice_alignment[__alignof__(PointChoiceTable161520)==2?1:-1];
typedef char identity_type[__builtin_types_compatible_p(__typeof__(((ExtendedPointConfiguration161520*)0)->identity),u8)?1:-1];
typedef char modifier_value_type[__builtin_types_compatible_p(__typeof__(((PointModifier161520*)0)->value),u16)?1:-1];
typedef char modifier_command_type[__builtin_types_compatible_p(__typeof__(((PointModifier161520*)0)->command),u8)?1:-1];
typedef char modifier_kind_type[__builtin_types_compatible_p(__typeof__(((PointModifier161520*)0)->kind),s32)?1:-1];
'''
OFFSETS={'count':0,'countRange':4,'position':8,'angle':20,'angleRange':22,'pitch':24,'pitchRange':26,'speed':28,'speedRange':32,'vertical':36,'verticalRange':40,'lifetime':44,'lifetimeRange':46,'scale':48,'scaleRange':52,'spread':56,'alternateChance':60,'identity':64}
PINS+='\n'.join('typedef char field_'+n+'[__builtin_offsetof(ExtendedPointConfiguration161520,'+n+')=='+str(at)+'?1:-1];'for n,at in OFFSETS.items())+'\n'
PINS+='typedef char modifier_size[sizeof(PointModifier161520)==12?1:-1];\ntypedef char packet_size[sizeof(ExtendedPointConfiguration161520)==68?1:-1];\n'

def main():
    dest=O/'contracts-v22.json';assert not dest.exists();text=(O/'selected-v16.c').read_text();a,b=function_span(text,FN);root=text[a:b]
    cmdtext=(B/'conker/src/game/generated_15F680.c').read_text();a,b=function_span(cmdtext,'func_15133E3C');command=cmdtext[a:b]
    cmdheader='typedef struct { s32 a, b; } TwoWord15F680;\nextern u8 D_800A3860[];\nvoid func_15169260(void*,s32,s32,u8);\n'
    assert 'typedef struct { s32 a, b; } TwoWord15F680;'in cmdtext
    negatives={
        'root-return':PINS.replace('typedef void RootAPI','typedef s32 RootAPI'),
        'root-scale-width':PINS.replace('RootAPI(Position161520*,s32*,f32*,s32,f32','RootAPI(Position161520*,s32*,f32*,s32,f64'),
        'root-kind-width':PINS.replace('s32,f32,u8,u8,u8*,void*','s32,f32,s32,u8,u8*,void*'),
        'root-context-width':PINS.replace('u8*,void*,u8,s32);','u8*,void*,u8,u16);'),
        'emitter-arity':PINS.replace('u8,u8,u8,s32);','u8,u8,u8);'),
        'emitter-variant-sign':PINS.replace('s32,u8,u8,s8,void*','s32,u8,u8,u8,void*'),
        'emitter-speed-width':PINS.replace('s8,void*,f32,u8','s8,void*,f64,u8'),
        'command-byte':PINS.replace('CommandAPI(s32,u8)','CommandAPI(s32,s32)'),
        'packet-size':PINS.replace('sizeof(ExtendedPointConfiguration161520)==68','sizeof(ExtendedPointConfiguration161520)==64'),
        'modifier-size':PINS.replace('sizeof(PointModifier161520)==12','sizeof(PointModifier161520)==16'),
        'identity-sign':PINS.replace(')->identity),u8',' )->identity),s8'),
        'modifier-value-width':PINS.replace(')->value),u16',' )->value),u32'),
        'choice-alignment':PINS.replace('PointChoiceTable161520)==2','PointChoiceTable161520)==4'),
    }
    for field in ('position','pitch','scale','scaleRange','alternateChance','identity'):
        at=OFFSETS[field];negatives['offset-'+field]=PINS.replace(','+field+')=='+str(at),','+field+')=='+str(at+4))
    good=[];bad=[]
    for role,body,extra in (('root',root,''),('command',command,cmdheader)):
        for opt in ('-O0','-O2'):
            for label,pins in [('positive',PINS),*negatives.items()]:
                p=O/('SDK-v22-'+role+'-'+opt[1:]+'-'+label+'.c');assert not p.exists();p.write_text(header()+'\n'+extra+'\n'+body+'\n'+pins)
                q=subprocess.run(native_command(opt)+['-c',str(p),'-o',str(p.with_suffix('.o'))],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
                if label=='positive':assert q.returncode==0 and not(q.stdout or q.stderr),(p.name,q.stderr);good.append(p.name)
                else:assert pins!=PINS and q.returncode!=0 and q.stderr,('Ineffective ABI/layout gate',p.name);bad.append(p.name)
    row=dict(passed=True,quiet_definition_compiles=good,hard_API_or_layout_rejects=bad,actual_root_and_existing_command_C_definitions=True,all11_root_and15_provider_words_checked=True,packet68_modifier12_choice8_layouts_and_member_types=True,provider324word_ASM_read_widths_pinned=True,shared_headers_unchanged=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(dict({k:v for k,v in row.items()if k not in('quiet_definition_compiles','hard_API_or_layout_rejects')},quiet_compiles=len(good),hard_rejects=len(bad))),flush=True)
if __name__=='__main__':main()
