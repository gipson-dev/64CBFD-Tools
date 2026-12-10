"""Qualify both full-owner layout routes and literal direct root equivalence."""
from tools.experiments.game_color_phase_callback_151621b8_match import *
from collections import Counter
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import restore_labels
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.alternative_source_draft_word_screen import emit_function

def assemble(text,label):
    src,obj=O/(label+'.s'),O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stdout+q.stderr;return obj
def emit(path,kind,overrides=None):
    kw=dict(filename=OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv',function_objects=overrides or{})
    return pg.emit_padded_assembly(path,O/'owner-retail-v19.s',**kw)if kind=='generated'else restore_labels(pc.emit_padded_assembly(path,B/'conker/retail_layout.us.txt',**kw),O/'owner-retail-v19.s')
def main():
    dest=O/'objects-v19.json';assert not dest.exists();assert json.loads((O/'selection-v18.json').read_bytes())['all143_words_direct']
    rows=pc.load_layout(B/'conker/retail_layout.us.txt',OWNER);assert len(rows)==78
    rom=(R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
    delta=0x15000000-0x2d4b0;lines=[]
    for row in rows:
        lines.append('glabel '+row['name'])
        for address in range(row['address'],row['end'],4):
            at=address-delta;w=struct.unpack_from('>I',rom,at)[0];lines.append('    /* %X %08X %08X */ .word 0x%08X'%(at,address,w,w))
        lines.append('endlabel '+row['name'])
    meta=O/'owner-retail-v19.s';assert not meta.exists();meta.write_text('\n'.join(lines)+'\n')
    baseline=O/'baseline-v2-owner.o';raw=O/'candidate-v17-owner.o';gold=B/('conker/build/'+SOURCE+'.o')
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v19')
    expected=payload(original,FN);actual=payload(raw,FN);assert actual==expected and len(actual[0])==572
    assert tuple(bound_blob(*actual,SYMBOLS))==struct.unpack('>143I',(O/'original-target.bin').read_bytes())
    assert same_functions(baseline,raw,(FN,))==77 and normalized_pools(baseline)==normalized_pools(raw)
    routes={}
    for kind in('generated','generic'):
        old=assemble(emit(baseline,kind),'baseline-v19-'+kind);assert old.read_bytes()==gold.read_bytes()
        reference=assemble(emit(baseline,kind,{FN:original}),'original-substitution-v19-'+kind)
        selected=assemble(emit(raw,kind),'selected-v19-'+kind)
        assert selected.read_bytes()==reference.read_bytes()and payload(selected,FN)==expected
        assert same_functions(old,selected,(FN,))==77 and normalized_pools(old)==normalized_pools(selected)
        routes[kind]=dict(SHA256=sha(selected),object=selected.name)
    assert routes['generated']['SHA256']==routes['generic']['SHA256']
    before,after=sections(baseline),sections(raw);assert set(before)==set(after)
    changed={n for n in before if before[n]!=after[n]};assert changed<={'.text','.symtab','.strtab','.rel.text','.mdebug','.reginfo','.options'}
    oldtext,fs,oldrefs=parse_object(baseline);newtext,gs,newrefs=parse_object(raw)
    def normalized(path,functions):
        table=[]
        for _,name,row,_ in symbol_rows(path.read_bytes()):
            v=list(row[1:]);typ=row[3]&15
            if typ==4:name='<C-source>'
            if name in functions:v[0]=0;v[1]=0 if name==FN else v[1]
            if name=='.text'and typ==3:v[:2]=[0,0]
            table.append((name,tuple(v)))
        return Counter(table)
    assert normalized(raw,gs)==normalized(baseline,fs)+Counter([('func_1515D4D4',(0,0,18,0,0))])
    assert before['.reginfo']==after['.reginfo']and before['.options']==after['.options']
    def orphan(path):
        data=path.read_bytes();pool=sections(path)['.strtab'][1];covered=bytearray(len(pool));covered[0]=1
        for _,n,row,_ in symbol_rows(data):covered[row[0]:row[0]+len(n)+1]=bytes([1])*(len(n)+1)
        out=[];start=0
        while start<len(pool):
            end=pool.index(0,start)
            if pool[start:end]and not all(covered[start:end+1]):assert not any(covered[start:end+1]);out.append(pool[start:end].decode())
            start=end+1
        return out
    inherited=orphan(baseline);assert inherited==orphan(raw)
    bindings={n for values in actual[1].values()for _,n in values};assert bindings=={'sinf','func_15144B68','func_1515D4D4','D_800BE9A4'}
    links=0
    for i,entry in enumerate((0x15008000,0x1f00fff0,0x10018010,0x15007ff0)):
        symbols={'sinf':0x15018000+i*0x10000,'func_15144B68':0x1502fff0+i*0x10000,'func_1515D4D4':0x15038010+i*0x10000,'D_800BE9A4':0x80007ff0+(i%2)*0x10000+(16 if i&2 else 0)}
        outputs=[]
        for label,path in(('original',original),('raw',raw),('generated',O/'selected-v19-generated.o'),('generic',O/'selected-v19-generic.o')):
            text,funcs,relocs=parse_object(path);source,missing=emit_function(text,funcs[FN],relocs,FN,symbols);assert not missing
            obj=assemble(source,'rebase-v19-%d-%s'%(i,label));ld=O/('rebase-v19-%d-%s.ld'%(i,label));elf=ld.with_suffix('.elf')
            ld.write_text('SECTIONS { .text 0x%X : SUBALIGN(4) { *(.text) } }\n'%entry+'\n'.join('%s = 0x%X;'%(n,v)for n,v in symbols.items()))
            q=subprocess.run(['mips-linux-gnu-ld','-m','elf32btsmip','-T',str(ld),'-e',FN,'-o',str(elf),str(obj)],capture_output=True,text=True);assert q.returncode==0,q.stderr
            data=sections(elf)['.text'][1];assert data[:572]==struct.pack('>143I',*bound_blob(*payload(path,FN),symbols));outputs.append(data);links+=1
        assert all(blob==outputs[0]for blob in outputs)
    guards=[row for row in csv.DictReader((B/'conker/retail_word_patches.us.csv').open())if row['filename']==OWNER]
    assert len(guards)==73 and not any(row['function']==FN for row in guards)
    result=dict(passed=True,selected_source='candidate-v17.c',all143_words_and_bindings_emit_directly=True,frame=40,
      whole_owners_equal_independent_original_assembly_substitution=True,routes=routes,raw_functions=78,unchanged_neighbors=77,
      prior_owner_guards_fixed=73,new_guard_rows=0,insertions=0,omissions=0,no_new_pools_or_tables=True,
      all_named_symbol_fields_accounted=True,new_undefined_provider_symbol_exactly_accounted=True,canonical_shared_header_and_two_local_prototypes_private=True,inherited_ASM_orphan_strings=len(inherited),orphan_strings_unchanged=True,
      reginfo_options_byte_identical=True,changed_raw_sections=sorted(changed),GNU_links=links,rebase_layouts=4,relocation_symbols=sorted(bindings),
      ROM_backed_layout_metadata_has_no_production_use=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
