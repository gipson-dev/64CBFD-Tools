"""SDK contracts and independent GNU relocation layouts for the full root."""
from tools.tests.game_transformed_quad_150cd59c_match_qualify import *
from tools.tests.test_game_projected_packet_draw import native_command
def header():
    source=(O/'selected-v12.c').read_text();start=source.index('typedef struct {');end=source.index('/* Build four transformed positions')
    return '#include <ultra64.h>\n'+source[start:end]+'\nVtx *func_150CD59C(void *,s16);\n'
def body():
    source=(O/'selected-v12.c').read_text();a=source.index('Vtx *func_150CD59C(');b=source.index('\ns32 func_150CD7F8',a);return source[a:b].rstrip()+'\n'
def main():
    dest=O/'interfaces-v17.json';assert not dest.exists();links=0
    # Link target-only objects with real GNU relocations, not only the in-house binder.
    objs=[RAW,O/'original-v12.o',O/'selected-v12-generated.o'];names=set(n for p in objs for rows in payload(p,FN)[1].values()for _,n in rows)
    # Whole raw/padded owners have additional externs in their unchanged neighbor.
    names|={n for p in objs for rows in parse_object(p)[2].values()for _,n in rows}
    for layout,low in enumerate((0,0x7ffc,0x8000,0xfffc)):
        syms=dict(SYMBOLS)
        for i,n in enumerate(sorted(names)):syms[n]=(0x15700000 if n.startswith('func_')or n=='memcpy'else 0x80700000)+i*0x10000+low
        script=O/('links-v17-%d.ld'%layout)
        # Targets have different offsets inside their whole owners. Place each
        # section so the actual function symbol always begins at ENTRY.
        images=[]
        for j,p in enumerate(objs):
            offset=parse_object(p)[1][FN]['value'];script.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%(ENTRY-offset)+'\n'.join(n+' = 0x%X;'%syms[n]for n in sorted(names))+'\n')
            elf=O/('link-v17-%d-%d.elf'%(layout,j));cmd=['mips-linux-gnu-ld','-T',str(script),'-o',str(elf),str(p)]
            x=subprocess.run(cmd,cwd=C,capture_output=True,text=True);elf.with_suffix('.log').write_text(x.stdout+x.stderr);assert x.returncode==0 and not(x.stdout or x.stderr),x.stderr
            data=elf.read_bytes();at=elf_slot_offset(data,ENTRY,604);actual=struct.unpack('>151I',data[at:at+604]);assert actual==tuple(bound_blob(*payload(p,FN),syms));images.append(actual);links+=1
        assert normalized(images[0])==images[1]==images[2]
    specs={'root':'__builtin_types_compatible_p(__typeof__(func_150CD59C),Vtx*(void*,s16))','buffer':'__builtin_types_compatible_p(__typeof__(func_151D5D60),void(void*,s16,s32,Vtx**,u8*))','copy':'__builtin_types_compatible_p(__typeof__(memcpy),void*(void*,const void*,u32))','matrix':'__builtin_types_compatible_p(__typeof__(func_150A8050),void(f32(*)[4],f32,f32,f32))','point':'__builtin_types_compatible_p(__typeof__(func_150A7960),void(f32(*)[4],f32,f32,f32,f32*,f32*,f32*))','size':'sizeof(TransformedQuadOwner150CD59C)==336','pointer':'sizeof(void*)==4','Vtx':'sizeof(Vtx)==16'}
    for n,off in dict(halfWidth=0x2c,halfHeight=0x30,x=0x34,y=0x38,z=0x3c,rotationX=0x40,rotationY=0x44,rotationZ=0x48,velocityX=0x4c,velocityY=0x50,velocityZ=0x54,vertexTemplate=0xc0,buffers=0x100,field114=0x114).items():specs['offset_'+n]='__builtin_offsetof(TransformedQuadOwner150CD59C,'+n+')=='+str(off)
    for n,typ in dict(halfWidth='f32',field114='f32',buffers='u8*[4]',vertexTemplate='Vtx[4]').items():specs['type_'+n]='__builtin_types_compatible_p(__typeof__(((TransformedQuadOwner150CD59C*)0)->'+n+'),'+typ+')'
    pin=lambda k,v:'typedef char pin_'+k+'[('+v+')?1:-1];\n';source=header()+body();good=bad=0
    for opt in('-O0','-O2'):
        for label in('positive',*specs):
            # Every rejection negates one independently true concrete ABI fact.
            text=source+''.join(pin(k,('!('+v+')')if k==label else v)for k,v in specs.items());p=O/('SDK-v17-'+opt[1:]+'-'+label+'.c');p.write_text(text)
            x=subprocess.run(native_command(opt)+['-fno-builtin','-c',str(p),'-o',str(p.with_suffix('.o'))],cwd=R,capture_output=True,text=True);p.with_suffix('.log').write_text(x.stdout+x.stderr)
            if label=='positive':assert x.returncode==0 and not(x.stdout or x.stderr),x.stderr;good+=1
            else:assert x.returncode and x.stderr,label;bad+=1
    row=dict(passed=True,GNU_links=links,independent_carry_layouts=4,all151_bound_raw_normalizations_equal_original_and_padded=True,quiet_SDK_compilations=good,ABI_offset_member_rejections=bad,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
