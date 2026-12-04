"""Complete production owner, original substitution and isolated alternate padder."""
import csv,io,json,struct,sys
from tools.experiments import game_actor_corner_burst_1506e0ec_match as p
from tools.tests.game_actor_corner_burst_1506e0ec_programs import ORDER,normalize,streams,LABEL
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='game_981E0'
def alloc_sections(path):
    data=path.read_bytes();header=struct.unpack_from('>16sHHIIIIIHHHHHH',data);sections=[struct.unpack_from('>10I',data,header[6]+i*header[11])for i in range(header[12])];strings=sections[header[13]];names=data[strings[4]:strings[4]+strings[5]]
    string=lambda table,at:table[at:table.index(b'\0',at)].decode()
    symtab=next(row for row in sections if row[1]==2);st=sections[symtab[6]];symnames=data[st[4]:st[4]+st[5]];symbols=[string(symnames,struct.unpack_from('>I',data,at)[0])for at in range(symtab[4],symtab[4]+symtab[5],16)];result={}
    for i,row in enumerate(sections):
        name=string(names,row[0])
        if not row[2]&2 or name=='.text':continue
        reloc=[]
        for table in sections:
            if table[1]!=9 or table[7]!=i:continue
            for at in range(table[4],table[4]+table[5],8):
                offset,info=struct.unpack_from('>II',data,at);reloc.append((offset,info&255,symbols[info>>8]))
        result[name]=(row[1:4],row[8:],data[row[4]:row[4]+row[5]],tuple(reloc))
    return result
def assemble(text,label):
    path=p.O/(label+'.s');obj=p.O/(label+'.o')
    if obj.exists():
        assert path.read_text()==text and not(p.O/(label+'-as.log')).read_text()
        return obj
    path.write_text(text)
    q=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def metadata():
    rows=pc.load_layout(p.B/'conker/retail_layout.us.txt',OWNER);rompath=p.R/'conker/conker.us.bin';assert p.sha(rompath)==json.loads((p.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];rom=rompath.read_bytes();lines=[]
    for row in rows:
        lines.append('glabel '+row['name'])
        for va in range(row['address'],row['end'],4):
            offset=va-0x15000000+0x2d4b0;word=struct.unpack_from('>I',rom,offset)[0];lines.append(f'/* {offset:X} {va:08X} {word:08X} */ .word 0x{word:08X}')
    path=p.O/'original-owner-reference.s';path.write_text('\n'.join(lines)+'\n');assert len(pg.parse_retail_slice(path)[2])==len(rows)==328;return path
def main():
    original,raw,projected=streams();src=(p.O/'original-target.s').read_text();asm='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+src.replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
    original_obj=assemble(asm,'original-target-qualified');value,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,desired=p.payload(original_obj,p.FN)
    assert len(value)==484 and len(truth)==480
    unbound=normalize(list(struct.unpack('>121I',value)));assert struct.pack('>120I',*unbound)==truth
    projected_refs={new*4:refs[item*4]for new,item in enumerate(ORDER)if isinstance(item,int)and item!=86 and item*4 in refs};assert projected_refs==desired,(projected_refs,desired)
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;existing=list(reader);assert not any(row['function']==p.FN for row in existing)
    binding=lambda values:';'.join(kind+':'+name for kind,name in values)or'-';rows=[]
    cursor=0
    for i,w in enumerate(struct.unpack('>121I',value)):
        omit=i in(64,85);new=cursor;replacement=0 if omit else unbound[new];before=refs.get(i*4,[]);after=[]if omit else projected_refs.get(new*4,[])
        if not omit:cursor+=1
        if i==73:cursor+=1
        if not omit and w==replacement and before==after and i!=73:continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(i*4),expected=f'0x{w:08X}',replacement=f'0x{replacement:08X}',expected_relocations=binding(before),replacement_relocations=binding(after),note='Normalize proved pointer roles and schedule; reuse loads and repeat the source finite Z negation',omit='true'if omit else'false')
        if i==73:row['insert_after']=f'0x{struct.unpack_from(">I",value,73*4)[0]:08X}';row['insert_after_relocations']='-'
        rows.append(row)
    assert cursor==120
    text=io.StringIO(newline='');writer=csv.DictWriter(text,fields,lineterminator='\n');writer.writerows(rows);guards=p.O/'selected-guards.csv';guards.write_bytes(old+text.getvalue().encode());(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
    assert guards.read_bytes().startswith(old)and len(list(csv.DictReader(io.StringIO(guards.read_text()))))==len(existing)+len(rows)
    before=p.O/'before-owner.o';selected=p.O/'selected-owner.o';assert p.same_functions(before,selected,{p.FN})==327 and p.normalized_pools(before)==p.normalized_pools(selected)
    before_alloc,selected_alloc=alloc_pools(before),alloc_pools(selected)
    assert {k:v for k,v in before_alloc.items()if k!='.reginfo'}=={k:v for k,v in selected_alloc.items()if k!='.reginfo'}
    masks=[list(struct.unpack('>6I',row['.reginfo'][4]))for row in(before_alloc,selected_alloc,alloc_pools(original_obj))]
    assert masks[:2]==[[0xe3fffffe,0,0x03ffffff,0,0,0x7ff0],[0xe3fffffe,0,0x3fffffff,0,0,0x7ff0]]
    assert masks[0][2]^masks[1][2]==0x3c000000
    # F26/F28 are actual retail values; F27/F29 are their saved o32 doubleword partners.
    assert struct.pack('>I',0xf7ba0048)in truth and struct.pack('>I',0xf7bc0050)in truth
    reference=metadata();padded={};rejections=[]
    for phase,obj,mf in(('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,guards)):
        padded[phase]=assemble(pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=mf),phase+'-generic')
        if phase=='before':assert padded[phase].read_bytes()==(p.O/'before-padded-owner.o').read_bytes()
        try:pg.emit_padded_assembly(obj,reference,filename=OWNER,word_patches_path=mf)
        except ValueError as exc:assert 'patched func_1506EE60 is 0x50 bytes'in str(exc);rejections.append(str(exc))
        else:raise AssertionError('Preexisting alternate whole-owner boundary changed')
    substitute=assemble(pc.emit_padded_assembly(before,p.B/'conker/retail_layout.us.txt',OWNER,function_objects={p.FN:original_obj},word_patches_path=p.B/'conker/retail_word_patches.us.csv'),'original-substitution-generic')
    assert substitute.read_bytes()==padded['selected'].read_bytes()and p.payload(padded['selected'],p.FN)==(truth,desired)
    assert p.same_functions(padded['before'],padded['selected'],{p.FN})>=327 and alloc_sections(padded['before'])==alloc_sections(padded['selected'])
    isolated=assemble(assembly(value,refs,p.FN),'isolated-raw');scoped=p.O/'isolated-guards.csv';out=io.StringIO(newline='');writer=csv.DictWriter(out,fields,lineterminator='\n');writer.writeheader();writer.writerows(rows);scoped.write_text(out.getvalue())
    alternate=assemble(pg.emit_padded_assembly(isolated,p.O/'original-target.s',filename=OWNER,word_patches_path=scoped),'isolated-generated');assert p.payload(alternate,p.FN)==p.payload(padded['selected'],p.FN)
    controls=[]
    for name,key,new in(('word','expected','0x27BDFF21'),('binding','expected_relocations','R_MIPS_HI16:D_800D1580')):
        changed=[dict(row)for row in rows];changed[0][key]=new;out=io.StringIO(newline='');writer=csv.DictWriter(out,fields,lineterminator='\n');writer.writeheader();writer.writerows(changed);bad=p.O/('negative-'+name+'.csv');bad.write_text(out.getvalue());full=p.O/('negative-'+name+'-full.csv');full.write_bytes(old+out.getvalue().split('\n',1)[1].encode())
        for kind in('generic','generated'):
            try:
                if kind=='generic':pc.emit_padded_assembly(selected,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=full)
                else:pg.emit_padded_assembly(isolated,p.O/'original-target.s',filename=OWNER,word_patches_path=bad)
            except ValueError as exc:assert 'stale'in str(exc)and p.FN in str(exc);controls.append(dict(padder=kind,control=name,rejected=True))
            else:raise AssertionError(('Ineffective guard control',kind,name))
    report=dict(function=p.FN,raw_words=121,retail_words=120,frame=224,guard_rows=len(rows),relocation_guard_rows=sum(row['expected_relocations']!=row['replacement_relocations']for row in rows),insertions=1,omissions=2,inserted_word_is_source_written_constant_NEG=True,all327_raw_and_padded_neighbors_fixed=True,literal_pools_and_padded_metadata_fixed=True,raw_register_masks=masks,only_raw_metadata_delta_is_retail_F26_to_F29_saved_pairs=True,complete_production_owner_equal_original_substitution=True,isolated_alternate_leaf_equal=True,alternate_complete_owner_preexisting_rejections=rejections,old_guard_history_bytes_preserved=len(old),effective_guard_controls=controls,source_sha256=p.sha(p.O/'selected-source.c'),raw_owner_sha256=p.sha(selected),padded_owner_sha256=p.sha(padded['selected']),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
