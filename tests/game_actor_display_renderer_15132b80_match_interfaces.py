"""GNU carry layouts and actual root, callback and provider SDK contracts."""
from tools.tests.game_actor_display_renderer_15132b80_match_qualify import *
from tools.tests.test_game_projected_packet_draw import native_command

def header():
    source=(O/'selected-v17.c').read_text();start=source.index('typedef Gfx *(*ActorDrawCallback15132B80)');end=source.index('} ActorRender15132B80;',start)+len('} ActorRender15132B80;')
    resources=source[source.index('typedef struct ExtendedResource15F680'):source.index('} ExtendedResourceNode15F680;')+len('} ExtendedResourceNode15F680;')]
    return '#include <ultra64.h>\n#include "structs.h"\n'+resources+'\n'+source[start:end]+'''\nextern u8 D_800BE9C0;
Gfx *func_15132B80(Gfx *,void *,s16);
Gfx *func_15133E84(Gfx *,u8 *,s32);Gfx *func_15133EB8(Gfx *,u8 *,s32);Gfx *func_15133FD8(Gfx *,u8 *,s32);
Gfx *func_15133EEC(Gfx *,u16,u8,s32);
'''
def root_view(obj,label):
    raw,refs=payload(obj,FN);lines=['.text','.set noat','.set noreorder','.globl '+FN,'.type '+FN+', @function',FN+':']+['.word 0x%08X'%w[0]for w in struct.iter_unpack('>I',raw)]
    for at,rows in sorted(refs.items()):
        for kind,name in rows:lines.append('.reloc '+FN+'+'+str(at)+', '+kind+', '+name)
    lines.append('.size '+FN+',.-'+FN);p=assemble('\n'.join(lines)+'\n',label);assert payload(p,FN)==payload(obj,FN);return p
def main():
    dest=O/'interfaces-v20.json';assert not dest.exists();objects=(root_view(RAW,'raw-root-v20'),O/'original-v17.o',root_view(O/'selected-v17-generated.o','padded-root-v20'));refs=payload(objects[0],FN)[1];names=sorted({n for rows in refs.values()for _,n in rows});links=0
    for index,low in enumerate((0,0x7FFC,0x8000,0xFFF8)):
        symbols=dict(SYMBOLS)
        for i,n in enumerate(names):symbols[n]=(0x15700000 if n.startswith('func_')else 0x80700000)+i*0x10000+low
        script=O/('link-v20-%d.ld'%index);script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%ENTRY+'\n'.join(n+' = 0x%X;'%symbols[n]for n in names)+'\n');images=[]
        for j,obj in enumerate(objects):
            elf=O/('link-v20-%d-%d.elf'%(index,j));q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(obj)],cwd=C,capture_output=True,text=True);elf.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            data=elf.read_bytes();at=elf_slot_offset(data,ENTRY,604);actual=tuple(struct.unpack('>151I',data[at:at+604]));assert actual==tuple(bound_blob(*payload(obj,FN),symbols));hit=[r for _,n,r,_ in symbol_rows(data)if n==FN];assert len(hit)==1 and hit[0][1:3]==(ENTRY,604);images.append(actual);links+=1
        assert normalized(images[0])==images[1]==images[2]
    selected=(O/'selected-v17.c').read_text();source=header()
    for name in(FN,'func_15133E84','func_15133EB8','func_15133FD8'):
        a,b=function_span(selected,name);source+=selected[a:b]+'\n'
    provider=(B/'conker/src/game_16EE20.c').read_text();source+='''extern s16 D_800DD1C8,D_800DD1CA,D_800DD1CC,D_800DD1CE;
extern u32 D_800DD1FC,D_800DD200;
extern s32 D_800D9E10[];extern u8 D_800D9E20,D_800D9E21,D_800D9BD0[][2][8];
Gfx *func_1515E544(Gfx *,s32,u8,u8,u8 *);
Gfx *func_1515D914(Gfx *,s32,s32,s32,s32,s32,u8 *,s32,u8 *,u8 *,s32,u8 *,s32,u8 **);
'''
    for name in('func_15142C10','func_15142B7C','func_151462C8'):
        a,b=function_span(provider,name);source+=provider[a:b]+'\n'
    # Independently recover the complete descriptor view from the actual
    # provider owner and require identical members, not just equal size.
    end=provider.index('} GameLightingDescriptor;')+len('} GameLightingDescriptor;');start=provider.rfind('typedef struct {',0,end)
    actual_type=provider[start:end].replace('} GameLightingDescriptor;','} ActualLightingDescriptor;')
    source+=actual_type+'\n'
    specs={
      'root':'__builtin_types_compatible_p(__typeof__(func_15132B80),Gfx*(Gfx*,void*,s16))',
      'callback':'__builtin_types_compatible_p(ActorDrawCallback15132B80,Gfx*(*)(Gfx*,u8*,s32))',
      'environment':'__builtin_types_compatible_p(__typeof__(func_15142C10),Gfx*(Gfx*,s32,s32,s32,s32,u8*))',
      'geometry':'__builtin_types_compatible_p(__typeof__(func_15142B7C),Gfx*(Gfx*,u32,u32))',
      'lighting':'__builtin_types_compatible_p(__typeof__(func_151462C8),Gfx*(Gfx*,GameLightingDescriptor*,u8,u8*,u8,s16,struct17*,u8,s32))',
      'actor_size':'sizeof(ActorRender15132B80)==384','actor_align':'__alignof__(ActorRender15132B80)==__alignof__(Mtx)',
      'lighting_size':'sizeof(GameLightingDescriptor)==32'}
    for fn in('func_15133E84','func_15133EB8','func_15133FD8'):specs['type_'+fn]='__builtin_types_compatible_p(__typeof__('+fn+'),Gfx*(Gfx*,u8*,s32))'
    offsets={'position':0x38,'flags':0x60,'alpha':0x70,'callback':0x79,'lightingMode':0x7A,'lightingActor':0x7C,'lightingSlot':0x80,'resourceNode':0x8C,'matrices':0x90,'extra':0x128,'lighting':0x14C}
    for field,at in offsets.items():specs['offset_'+field]='__builtin_offsetof(ActorRender15132B80,'+field+')=='+str(at)
    for field,typ in {'flags':'u32','alpha':'u8','callback':'s8','lightingMode':'u8','lightingActor':'u8*','lightingSlot':'u8','resourceNode':'ExtendedResourceNode15F680*','extra':'s32'}.items():specs['member_'+field]='__builtin_types_compatible_p(__typeof__(((ActorRender15132B80*)0)->'+field+'),'+typ+')'
    for field in('capacity','count','pad5','lights','ambient','channels'):
        specs['descriptor_'+field]='__builtin_types_compatible_p(__typeof__(((GameLightingDescriptor*)0)->'+field+'),__typeof__(((ActualLightingDescriptor*)0)->'+field+'))&&__builtin_offsetof(GameLightingDescriptor,'+field+')==__builtin_offsetof(ActualLightingDescriptor,'+field+')'
    specs.update(node_resource_type='__builtin_types_compatible_p(__typeof__(((ExtendedResourceNode15F680*)0)->resource),ExtendedResource15F680*)',node_resource_offset='__builtin_offsetof(ExtendedResourceNode15F680,resource)==0',resource_data_type='__builtin_types_compatible_p(__typeof__(((ExtendedResource15F680*)0)->data),void*)',resource_data_offset='__builtin_offsetof(ExtendedResource15F680,data)==0')
    wrong={k:'!('+v+')'for k,v in specs.items()}
    wrong.update(root=specs['root'].replace('void*,s16','void*,u16'),callback=specs['callback'].replace('u8*,s32','u8*,u32'),actor_size='sizeof(ActorRender15132B80)==380',actor_align='__alignof__(ActorRender15132B80)==2*__alignof__(Mtx)',lighting_size='sizeof(GameLightingDescriptor)==28')
    for field,at in offsets.items():wrong['offset_'+field]='__builtin_offsetof(ActorRender15132B80,'+field+')=='+str(at+4)
    wrong['environment']=specs['environment'].replace('s32,s32,s32,s32','s32,u32,s32,s32')
    wrong['geometry']=specs['geometry'].replace('Gfx*,u32,u32','Gfx*,s32,u32')
    wrong['lighting']=specs['lighting'].replace('struct17*,u8,s32','struct17*,u8,u32')
    for fn in('func_15133E84','func_15133EB8','func_15133FD8'):
        key='type_'+fn;wrong[key]=specs[key].replace(',Gfx*(', ',s32(')
    for field,wrongtype in {'flags':'s32','alpha':'s8','callback':'u8','lightingMode':'u16','lightingActor':'u8**','lightingSlot':'u16','resourceNode':'Gfx***','extra':'u32'}.items():
        key='member_'+field;actual=specs[key];end=actual.rfind(',');wrong[key]=actual[:end+1]+wrongtype+')'
    for field in('capacity','count','pad5','lights','ambient','channels'):
        key='descriptor_'+field;wrong[key]=specs[key]+'+1'
        # Parenthesize the wrong offset instead of adding to a truth value.
        wrong[key]=specs[key].replace('==__builtin_offsetof(ActualLightingDescriptor,'+field+')','==(__builtin_offsetof(ActualLightingDescriptor,'+field+')+1)')
    wrong.update(node_resource_type=specs['node_resource_type'].replace(',ExtendedResource15F680*)',',Gfx**)'),node_resource_offset='__builtin_offsetof(ExtendedResourceNode15F680,resource)==4',resource_data_type=specs['resource_data_type'].replace(',void*)',',Gfx*)'),resource_data_offset='__builtin_offsetof(ExtendedResource15F680,data)==4')
    assert set(wrong)==set(specs)and all(not v.startswith('!(')for v in wrong.values())
    pin=lambda k,v:'typedef char pin_'+k+'[('+v+')?1:-1];\n';pins=''.join(pin(k,v)for k,v in specs.items());good=bad=0
    for opt in('-O0','-O2'):
        for label in('positive',*specs):
            contracts=pins if label=='positive'else pins.replace(pin(label,specs[label]),pin(label,wrong[label]));p=O/('SDK-v20-'+opt[1:]+'-'+label+'.c');p.write_text(source+contracts)
            q=subprocess.run(native_command(opt)+['-c',str(p),'-o',str(p.with_suffix('.o'))],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            if label=='positive':assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;good+=1
            else:assert q.returncode and q.stderr,('Ineffective contract',label);bad+=1
    row=dict(passed=True,GNU_links=links,carry_layouts=4,all604_normalized_raw_original_padded_bytes_and_bindings_equal=True,guard_normalization_commutes_with_independent_rebases=True,quiet_SDK_root_all3callbacks_and_all3providers_compiles=good,hard_API_member_and_offset_rejections=bad,actual_provider_descriptor_members_identical=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
