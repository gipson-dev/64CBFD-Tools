"""Qualify full semantic C, both owner padders and the original switch binding."""
from tools.experiments.game_display_list_interpreter_15040a78_match import *
from tools import pad_c_object as pc,pad_generated_object as pg
from tools.experiments.game_remaining_donor_candidates import function_span
import io,re
LABEL='selected-v12';RAW=O/(LABEL+'-owner.o');GUARDS=O/'proposed-guards-v12.csv';ORIGINAL=O/'original-v12.o';SKELETON=O/'retail-owner-v12.s'
def assemble(text,label):
    p=O/(label+'.s');ob=p.with_suffix('.o');assert not p.exists()and not ob.exists();p.write_text(text)
    cmd=list(json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe'][-1]);cmd[cmd.index('-o')+1]=ob.relative_to(C).as_posix();cmd[-1]=p.relative_to(C).as_posix()
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);p.with_suffix('.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return ob
def identities(p):
    text,fs,rs=parse_object(p)
    return {n:dict(size=f['size'],body_SHA256=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),relocations={str(a-f['value']):[list(x)for x in rr]for a,rr in rs.items()if f['value']<=a<f['value']+f['size']})for n,f in fs.items()}
def emit(obj,generic,guards,overrides=None):
    kw=dict(word_patches_path=guards,function_objects=overrides,rodata_symbol='jtbl_80098A94_game')
    if generic:return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,**kw)
    return pg.emit_padded_assembly(obj,SKELETON,filename=OWNER,**kw)
def main():
    dest=O/'qualification-v12.json';assert not dest.exists()and json.loads((O/'model-v11.json').read_bytes())['passed']
    source=(O/'candidate-v10-field-widths.c').read_text()
    source=source.replace('/* Generated placeholder declarations. */','/* Selective display-list interpreter interface. */').replace('/* End generated placeholder declarations. */','')
    stale='// contains delay slot\n/* Non-matching C placeholders for asm/nonmatchings/game_6D800/func_15040A78.s. */\n';assert source.count(stale)==1;source=source.replace(stale,'')
    source=source.replace('    Gfx *returns[20];','    /* Balanced nested calls use this bounded twenty-entry workspace. */\n    Gfx *returns[20];')
    source=source.replace('                    for (i = 0; i < count; i++) {','                    /* Retain the empty retail vertex delay. */\n                    for (i = 0; i < count; i++) {')
    selected=O/(LABEL+'.c');assert not selected.exists();selected.write_text(source);execute(selected,LABEL)
    assert identities(RAW)==identities(O/'candidate-v10-field-widths-owner.o')and normalized_pools(RAW)==normalized_pools(O/'candidate-v10-field-widths-owner.o')
    original=assemble((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-v12');raw,refs=payload(RAW,FN);gold,gr=payload(original,FN);assert len(raw)==len(gold)==592
    assert struct.pack('>148I',*bound_blob(gold,gr,SYMBOLS))==(O/'original-target.bin').read_bytes()
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();rows=[];maprefs=lambda rr:[(k,'jtbl_80098A94_game'if n=='.rodata'else n)for k,n in rr]
    rel=lambda rr:';'.join(k+':'+n for k,n in rr)or'-'
    for i,(a,b)in enumerate(zip(struct.unpack('>148I',raw),struct.unpack('>148I',gold))):
        at=4*i
        if a==b and maprefs(refs.get(at,[]))==gr.get(at,[]):continue
        rows.append(dict(filename=OWNER,function=FN,offset='0x%X'%at,expected='0x%08X'%a,replacement='0x%08X'%b,expected_relocations=rel(refs.get(at,[])),replacement_relocations=rel(gr.get(at,[])),note='Normalize qualified interpreter register and stack allocation, switch scheduling, and legal segment end binding',insert_after='',insert_after_relocations='',omit='false'))
    buf=io.StringIO(newline='');writer=csv.DictWriter(buf,fieldnames=list(csv.DictReader(old.decode().splitlines()).fieldnames),lineterminator='\r\n');writer.writerows(rows);GUARDS.write_bytes(old+buf.getvalue().encode());assert GUARDS.read_bytes().startswith(old)
    # Generated-owner padding needs only the original owner/slot address map.
    # Derive it from the pinned layout and ROM, without inventing C boundaries.
    layout=[r for r in list(csv.reader((B/'conker/retail_layout.us.txt').read_text().splitlines()))[1:]if r[0]=='game'and r[1]==OWNER];assert len(layout)==65
    rom=(R/'conker/conker.us.bin').read_bytes();skeleton=['.text']
    for r in sorted(layout,key=lambda r:int(r[3],0)):
        name=r[2];start=int(r[3],0);end=int(r[4],0);at=start-0x15000000+0x2D4B0;skeleton.append('glabel '+name)
        for j,(w,)in enumerate(struct.iter_unpack('>I',rom[at:at+end-start])):skeleton.append('/* %X %X %08X */ .word 0x%08X'%(at+4*j,start+4*j,w,w))
        skeleton.append('endlabel '+name)
    SKELETON.write_text('\n'.join(skeleton)+'\n');outputs={}
    for label,generic in(('generic',True),('generated',False)):
        before=assemble(emit(O/'baseline-v4-owner.o',generic,B/'conker/retail_word_patches.us.csv'),'before-v12-'+label);assert before.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
        reference=assemble(emit(O/'baseline-v4-owner.o',generic,B/'conker/retail_word_patches.us.csv',{FN:ORIGINAL}),'reference-v12-'+label)
        fitted=assemble(emit(RAW,generic,GUARDS),'selected-v12-'+label);assert fitted.read_bytes()==reference.read_bytes()
        assert same_functions(fitted,before,(FN,))==64 and normalized_pools(fitted)==normalized_pools(before)
        assert struct.pack('>148I',*bound_blob(*payload(fitted,FN),SYMBOLS))==(O/'original-target.bin').read_bytes();outputs[label]=sha(fitted)
    assert outputs['generic']==outputs['generated']
    pool=normalized_pools(RAW)['.rodata'];assert len(pool[0])==32 and len(pool[1])==6 and all(n==FN for _,n,_ in pool[1])
    manifest=dict(function=FN,raw_words=148,frame=184,raw_owner_identities=identities(RAW),pool_normalized_SHA256=hashlib.sha256(pool[0]).hexdigest(),pool_bytes=32,pool_bindings=[list(x)for x in pool[1]],raw_six_switch_offsets=[off for _,_,off in pool[1]],original_six_switch_targets=json.loads((O/'interface-v8.json').read_bytes())['original_switch_targets'],retail_anchor='jtbl_80098A94_game',compiler_alignment_bytes=8,guard_rows=len(rows))
    (O/'pool-manifest-v12.json').write_text(json.dumps(manifest,indent=2)+'\n')
    row=dict(passed=True,raw_words=148,slot_words=148,frame=184,provisional_direct_words=json.loads((O/'candidate-v10-field-widths.json').read_bytes())['provisional_bound_direct_words'],guard_rows=len(rows),insertions=0,omissions=0,private_model_runtime_identity_exact=True,all64_other_raw_and_padded_functions_fixed=True,both_padders_whole_original_substitution_equal=True,padded_outputs=outputs,original_owner_map_derived_only_from_frozen_layout_and_ROM=True,portable_opcode_view_same_N64_body=True,source_SHA256=sha(selected),guard_SHA256=sha(GUARDS),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
