"""Independent GNU relocations and SDK32 promoted/narrow parameter contracts."""
from tools.tests.game_sound_dispatch_1509eff0_match_native import *
def root_view(obj,label):
    raw,refs=payload(obj,FN);lines=['.text','.set noat','.set noreorder','.globl '+FN,'.type '+FN+', @function',FN+':']
    lines+=['.word 0x%08X'%w[0]for w in struct.iter_unpack('>I',raw)]
    for offset,rows in sorted(refs.items()):
        for kind,name in rows:lines.append('.reloc '+FN+'+'+str(offset)+', '+kind+', '+(RODATA if name=='.rodata'else name))
    lines.append('.size '+FN+',.-'+FN);p=assemble('\n'.join(lines)+'\n',label)
    assert payload(p,FN)[0]==raw;return p
def main():
    dest=O/'interfaces-v14b.json';assert not dest.exists();objects=(root_view(RAW,'raw-root-v14b'),O/'original-v10.o',root_view(O/'selected-v10-generated.o','padded-root-v14b'));links=0
    refs=payload(objects[0],FN)[1];names=sorted({n for rows in refs.values()for _,n in rows})
    for index,low in enumerate((0,0x7FFC,0x8000,0xFFF8)):
        symbols=dict(SYMBOLS)
        for i,n in enumerate(names):symbols[n]=(0x15700000 if n.startswith('func_')else 0x80700000)+i*0x10000+low
        script=O/('link-v14b-%d.ld'%index);script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%ENTRY+'\n'.join(n+' = 0x%X;'%symbols[n]for n in names)+'\n');images=[]
        for j,obj in enumerate(objects):
            elf=O/('link-v14b-%d-%d.elf'%(index,j));q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(obj)],cwd=C,capture_output=True,text=True);elf.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            b=elf.read_bytes();at=elf_slot_offset(b,ENTRY,600);actual=b[at:at+600];assert actual==struct.pack('>150I',*bound_blob(*payload(obj,FN),symbols));images.append(actual);links+=1
        assert len(set(images))==1
    text=(O/'selected-v10.c').read_text();a,b=function_span(text,FN);prefix='#include <ultra64.h>\n'+text[text.index('extern s32 D_800D3840;'):text.index('/* These promoted')];root=text[a:b]
    rules={
      'func_1509F354':[('first','u32'),('last','u32'),('mask','u32'),('volume','u32'),('actorKey','s32'),('distance','s16'),('farDistance','u32')],
      'func_1509F47C':[('arg0','s32'),('arg1','s32'),('arg2','s32'),('arg3','s32'),('arg4','s16'),('arg5','s32')],
      'func_1509F4E8':[('first','s32'),('last','s32'),('volume','u16'),('index','s32'),('distance','u32')],
      'func_1509F5A8':[('arg0','s32'),('arg1','s32'),('arg2','u16')],
      'func_1509F5F4':[('arg0','u16'),('arg1','s32'),('arg2','s32'),('arg3','s16'),('arg4','s32'),('arg5','s32')],
      'func_1509F6B0':[('arg0','s32'),('arg1','u16'),('arg2','s16'),('arg3','u8')],
      'func_1509F6E8':[('arg0','s32'),('arg1','s32'),('arg2','u16'),('arg3','s32'),('arg4','s32')]}
    source=prefix+root+'\n';checks={}
    for name,params in rules.items():
        a,b=definition(text,name);sig=text[a:text.index('{',a)]
        pins=[]
        for param,typ in params:
            check='typedef char pin_'+param+'[__builtin_types_compatible_p(__typeof__('+param+'),'+typ+')?1:-1];'
            pins.extend((check,'(void)sizeof(pin_'+param+');'));checks[name+'-'+param]=(check,check.replace('),'+typ+')', '),'+('s64'if typ!='s64'else'u32')+')'))
        source+=sig+'{\n'+'\n'.join(pins)+'\n'+('return 0;'if not sig.startswith('void')else'')+'\n}\n'
    rootpin='typedef char root_api[__builtin_types_compatible_p(__typeof__(func_1509EFF0),u32(s32,s32*))?1:-1];'
    source+=rootpin+'\n';checks['root-return']=(rootpin,rootpin.replace('u32(s32,s32*)','s32(s32,s32*)'));checks['root-pointer']=(rootpin,rootpin.replace('u32(s32,s32*)','u32(s32,u32*)'))
    good=bad=0
    for opt in('-O0','-O2'):
        for label,change in [('positive',None)]+list(checks.items()):
            content=source if change is None else source.replace(*change);assert change is None or content!=source
            p=O/('contract-v14b-'+opt[1:]+'-'+label+'.c');p.write_text(content)
            q=subprocess.run(native_command(opt)+['-c',str(p),'-o',str(p.with_suffix('.o'))],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            if change is None:assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;good+=1
            else:assert q.returncode and q.stderr,('ineffective contract',label);bad+=1
    result=dict(passed=True,GNU_links=links,GNU_layouts=4,carry_boundaries=[hex(v)for v in(0,0x7FFC,0x8000,0xFFF8)],all600bytes_and_every_binding_equal=True,lossless_root_views=True,SDK32_quiet_positive_compiles=good,hard_parameter_and_root_contract_rejections=bad,all7_provider_named_parameter_types_from_actual_definitions=True,actual_root_body_compiled=True,shared_headers_unchanged=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
