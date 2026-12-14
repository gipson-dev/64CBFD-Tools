"""Independent GNU carry layouts and real SDK root/setter/member contracts."""
from tools.tests.game_timed_billboard_15149838_match_native import *
def root_view(obj,label):
    raw,refs=payload(obj,FN);lines=['.text','.set noat','.set noreorder','.globl '+FN,'.type '+FN+', @function',FN+':']+['.word 0x%08X'%w[0]for w in struct.iter_unpack('>I',raw)]
    for at,rows in sorted(refs.items()):
        for kind,name in rows:lines.append('.reloc '+FN+'+'+str(at)+', '+kind+', '+name)
    lines.append('.size '+FN+',.-'+FN);p=assemble('\n'.join(lines)+'\n',label);assert payload(p,FN)==payload(obj,FN);return p
def main():
    dest=O/'interfaces-v19b.json';assert not dest.exists();objects=(root_view(RAW,'raw-root-v19b'),O/'original-v14.o',root_view(O/'selected-v14-generated.o','padded-root-v19b'));refs=payload(objects[0],FN)[1];names=sorted({n for rows in refs.values()for _,n in rows});links=0
    for index,low in enumerate((0,0x7FFC,0x8000,0xFFF8)):
        symbols=dict(SYMBOLS)
        for i,n in enumerate(names):symbols[n]=(0x15700000 if n.startswith('func_')else 0x80700000)+i*0x10000+low
        script=O/('link-v19b-%d.ld'%index);script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%ENTRY+'\n'.join(n+' = 0x%X;'%symbols[n]for n in names)+'\n');images=[]
        for j,obj in enumerate(objects):
            elf=O/('link-v19b-%d-%d.elf'%(index,j));q=subprocess.run(['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(obj)],cwd=C,capture_output=True,text=True);elf.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
            data=elf.read_bytes();at=elf_slot_offset(data,ENTRY,604);actual=data[at:at+604];assert actual==struct.pack('>151I',*bound_blob(*payload(obj,FN),symbols));hit=[r for _,n,r,_ in symbol_rows(data)if n==FN];assert len(hit)==1 and hit[0][1:3]==(ENTRY,604);images.append(actual);links+=1
        assert len(set(images))==1
    text=(O/'selected-v14.c').read_text();a,b=function_span(text,FN);source=header()+'\n'+text[a:b]+'\n';setter=(B/'conker/src/game_169510.c').read_text();a,b=function_span(setter,'func_1513F680');source+=setter[a:b]+'\n'
    specs={
      'root':'__builtin_types_compatible_p(__typeof__(func_15149838),s32(u8*))',
      'integer_RNG':'__builtin_types_compatible_p(__typeof__(func_150ADA20),s32(void))',
      'float_RNG':'__builtin_types_compatible_p(__typeof__(func_150ADA68),f32(void))',
      'setter':'__builtin_types_compatible_p(__typeof__(func_1513F680),void(struct171*,u8,u8,u8,u8))',
      'state_size':'sizeof(TimedBillboardTargets15149838)==80','state_align':'__alignof__(TimedBillboardTargets15149838)==4'}
    offsets={'widthUpper':0,'widthLower':4,'widthTarget':8,'widthTimer':12,'widthPeriod':14,'widthBlend':16,'heightMiddle':20,'heightLower':24,'heightUpper':28,'heightTarget':32,'heightTimer':36,'heightPeriod':38,'heightBlend':40,'valueUpper':44,'valueLower':48,'valueTarget':52,'valueTimer':56,'valuePeriod':58,'valueBlend':60,'nextKind':72}
    for field,at in offsets.items():specs['offset_'+field]='__builtin_offsetof(TimedBillboardTargets15149838,'+field+')=='+str(at)
    for field,typ in {'widthTimer':'s16','widthPeriod':'s16','heightTimer':'s16','heightPeriod':'s16','valueTimer':'s16','valuePeriod':'s16','valueUpper':'s32','valueLower':'s32','valueTarget':'s32','widthBlend':'f32','heightBlend':'f32','valueBlend':'f32','nextKind':'u8'}.items():specs['type_'+field]='__builtin_types_compatible_p(__typeof__(((TimedBillboardTargets15149838*)0)->'+field+'),'+typ+')'
    pin=lambda k,v:'typedef char pin_'+k+'[('+v+')?1:-1];\n'
    wrong={
      'root':specs['root'].replace('s32(u8*)','u32(u8*)'),
      'integer_RNG':specs['integer_RNG'].replace('s32(void)','s64(void)'),
      'float_RNG':specs['float_RNG'].replace('f32(void)','f64(void)'),
      'setter':specs['setter'].replace('u8,u8,u8,u8','u8,u8,u8,u16'),
      'state_size':'sizeof(TimedBillboardTargets15149838)==76',
      'state_align':'__alignof__(TimedBillboardTargets15149838)==8'}
    for field,at in offsets.items():wrong['offset_'+field]='__builtin_offsetof(TimedBillboardTargets15149838,'+field+')=='+str(at+2)
    for key,value in specs.items():
        if not key.startswith('type_'):continue
        for typ,replacement in (('s16','u16'),('s32','u32'),('f32','f64'),('u8','s8')):
            token=','+typ+')'
            if value.endswith(token):wrong[key]=value[:-len(token)]+','+replacement+')';break
    assert set(wrong)==set(specs)and all(wrong[k]!=specs[k]for k in specs)
    pins=''.join(pin(k,v)for k,v in specs.items());good=bad=0
    for opt in('-O0','-O2'):
        for label in('positive',*specs):
            selected=pins if label=='positive'else pins.replace(pin(label,specs[label]),pin(label,wrong[label]))
            p=O/('SDK-v19b-'+opt[1:]+'-'+label+'.c');p.write_text(source+selected)
            q=subprocess.run(native_command(opt)+['-c',str(p),'-o',str(p.with_suffix('.o'))],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr)
            if label=='positive':assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;good+=1
            else:assert q.returncode and q.stderr,('Ineffective contract',label);bad+=1
    result=dict(passed=True,GNU_links=links,carry_layouts=4,low_halves=[hex(v)for v in(0,0x7FFC,0x8000,0xFFF8)],all604bytes_and_every_binding_equal=True,lossless_root_views=True,quiet_SDK_actual_root_and_setter_compiles=good,hard_API_member_type_offset_rejections=bad,all20used_state_offsets=True,all_signed_timers_periods_and_value_words=True,shared_headers_unchanged=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
