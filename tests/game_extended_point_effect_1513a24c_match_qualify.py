"""Natural root words/bindings, both padders, all owner neighbors and effects debug."""
from tools.experiments.game_extended_point_effect_1513a24c_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
import ast,csv
RAW=O/'selected-v16-owner.o';FX=O/'selected-v16-effects.o';ORIGINAL=O/'original-v19.o';GUARDS=B/'conker/retail_word_patches.us.csv'
EH=struct.Struct('>16sHHIIIIIHHHHHH');SH=struct.Struct('>10I')
helpers=(B/'tools/tests/game_ground_rebound_effect_151389a8_match_selection.py').read_text()
for name in ('sections','ecoff','effects_audit'):
    n=next(n for n in ast.parse(helpers).body if isinstance(n,ast.FunctionDef)and n.name==name)
    exec(compile(ast.get_source_segment(helpers,n),'<frozen-qualified-'+name+'>','exec'),globals())

def assemble(text,label):
    s=O/(label+'.s');p=O/(label+'.o');assert not s.exists()and not p.exists();s.write_text(text)
    recipe=json.loads((O/'baseline-v6-commands.json').read_bytes())['expanded_frozen_recipe'];cmd=list(recipe[-1]);cmd[cmd.index('-o')+1]=p.relative_to(C).as_posix();cmd[-1]=s.relative_to(C).as_posix()
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);(O/(label+'-assembly.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),(label,q.stdout+q.stderr);return p

def emit(raw,fx,overrides=None):
    return pc.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt',OWNER,function_objects={'func_15138BC0':fx,**(overrides or{})},word_patches_path=GUARDS,rodata_symbol='jtbl_800A4350_game')

def identities(p):
    text,fs,rs=parse_object(p)
    return {n:dict(size=f['size'],body_SHA256=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),relocations={str(a-f['value']):[list(x)for x in rr]for a,rr in rs.items()if f['value']<=a<f['value']+f['size']})for n,f in fs.items()}

def root_view(raw,label):
    data,refs=payload(raw,FN)
    lines=['.text','.set noat','.set noreorder','.globl '+FN,'.type '+FN+', @function',FN+':']
    lines+=['.word 0x%08X'%w for w in struct.unpack('>144I',data)]
    for offset,rows in sorted(refs.items()):
        for kind,name in rows:lines.append('.reloc '+FN+'+'+str(offset)+', '+kind+', '+name)
    lines.append('.size '+FN+',.-'+FN)
    p=assemble('\n'.join(lines)+'\n',label)
    assert payload(p,FN)==payload(raw,FN)and set(parse_object(p)[1])=={FN}
    return p

def main():
    dest=O/'qualification-v19.json';assert not dest.exists()
    selected=json.loads((O/'selected-v16.json').read_bytes());assert(selected['words'],selected['frame'],selected['direct_words'])==(144,176,144)
    assemble((O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-v19')
    assert payload(RAW,FN)==payload(ORIGINAL,FN)and len(payload(RAW,FN)[0])==576
    assert tuple(bound_blob(*payload(RAW,FN),SYMBOLS))==struct.unpack('>144I',(O/'original-target.bin').read_bytes())
    before=O/'baseline-v6-owner.o';bfx=O/'baseline-v6-effects.o';assert same_functions(before,RAW,(FN,))==63 and normalized_pools(before)==normalized_pools(RAW)
    debug=effects_audit(bfx,FX);(O/'effects-debug-v19.json').write_text(json.dumps(dict(passed=True,**debug),indent=2)+'\n')
    baseline=assemble(emit(before,bfx),'before-v19-canonical');reference=assemble(emit(before,bfx,{FN:ORIGINAL}),'reference-v19-canonical');fitted=assemble(emit(RAW,FX),'selected-v19-canonical')
    assert baseline.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes();assert reference.read_bytes()==fitted.read_bytes()
    assert same_functions(fitted,baseline,(FN,))==64 and normalized_pools(fitted)==normalized_pools(baseline)
    assert payload(fitted,FN)==payload(ORIGINAL,FN)and'.mdebug'not in sections(fitted.read_bytes())[1]
    root_guards=[r for r in csv.DictReader(GUARDS.read_text().splitlines())if r['filename']==OWNER and r['function']==FN];assert not root_guards
    isolated={}
    selected_view=root_view(RAW,'selected-root-view-v19')
    for label,raw in (('selected',selected_view),('original',ORIGINAL)):
        code=pg.emit_padded_assembly(raw,O/'original-target.s',filename=OWNER,word_patches_path=None)
        p=assemble(code,label+'-v19-generated-target');assert payload(p,FN)==payload(ORIGINAL,FN);assert set(parse_object(p)[1])=={FN};isolated[label]=p
    assert isolated['selected'].read_bytes()==isolated['original'].read_bytes()
    guards=[r for r in csv.DictReader(GUARDS.read_text().splitlines())if r['filename']==OWNER];assert len(guards)==63 and not any(r['function']==FN for r in guards)
    assert sha(C/'Makefile')==sha(B/'conker/Makefile')and sha(C/'retail_word_patches.us.csv')==sha(GUARDS)
    row=dict(passed=True,raw_words=144,frame=176,direct_words=144,alignment_words=0,new_guard_rows=0,insertions=0,omissions=0,
        raw_bytes_and_every_symbolic_binding_identical=True,actual_C_padder_whole_owner_equals_original_substitution=True,
        generated_padder_isolated_target_equals_original_substitution=True,generated_padder_full_owner_not_claimed=True,generated_root_view_all_original_payload_and_relocations_preserved=True,isolated_target_guard_set_independently_empty=True,
        other_raw_functions_fixed=63,other_padded_functions_fixed=64,owner_pools_fixed=True,
        retained_effect_override_nonallocated_debug_only=True,effects_audit='effects-debug-v19.json',prior_owner_guards=63,
        Makefile_and_guards_unchanged=True,compiler_profile_unchanged=True,padded_SHA256=sha(fitted),
        source_SHA256=sha(O/'selected-v16.c'),source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
