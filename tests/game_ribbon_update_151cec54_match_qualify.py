from tools.experiments.game_ribbon_update_151cec54_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'selected-v31-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x151CEC54
BEFORE_GUARDS=B/'conker/retail_word_patches.us.csv';GUARDS=O/'selected-guards-v11.csv'
def assemble(text,label):
    src=O/(label+'.s');obj=O/(label+'.o')
    assert not src.exists() and not obj.exists()
    src.write_text(text)
    cmd=['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',obj.relative_to(C).as_posix(),src.relative_to(C).as_posix()]
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True)
    (O/(label+'-assembly.log')).write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj

def identities(p):
    text,fs,rs=parse_object(p)
    return {n:dict(body=hashlib.sha256(text[f['value']:f['value']+f['size']]).hexdigest(),size=f['size'],refs={str(at-f['value']):[list(v)for v in rows]for at,rows in rs.items()if f['value']<=at<f['value']+f['size']})for n,f in fs.items()}



from collections import Counter
def normalize(words):
    """Derive the retail register choice and schedule from the compiler words."""
    a=list(words);assert len(a)==307
    # The two unconditional constants use dead scratch registers on the
    # skipped paths. Keep branch targets, predicates and delay slots intact.
    assert a[122:126]==[0x45020000+(303-123),0x24020001,0x80ee002e,0x24090028]
    a[122:126]=[a[125],a[122]-1,a[123],a[124]]
    assert a[268:273]==[0x45000000+(294-269),0,0x46000004,0x3c01424c,0x44816000]
    a[265:273]=[a[271]]+a[265:268]+[a[268]-1,0,a[272],a[270]]
    assert 124+(a[123]&65535)==303 and 270+(a[269]&65535)==294
    # Only the named integer operands hold a signed ring index or joint pointer.
    uses={198:(16,),199:(16,21),200:(16,),201:(11,),202:(21,),203:(16,21),204:(16,),
          205:(16,21),206:(16,),207:(11,),208:(16,21),209:(16,),210:(11,),211:(21,),
          212:(16,21),213:(16,),214:(16,21),215:(16,),216:(11,),217:(16,21),
          218:(16,),219:(16,),228:(21,),234:(11,),235:(21,),236:(21,),239:(21,),
          284:(21,),286:(21,),289:(21,),293:(21,),298:(21,),299:(21,),300:(21,),301:(21,)}
    for i,fields in uses.items():
        for shift in fields:
            assert (a[i]>>shift)&31 in (2,3)
            a[i]^=1<<shift
    # Delay the return value until the last store has consumed v0.
    assert a[276]==0x24020001 and a[292]==0x1000000a and a[293]==0xe44a001c
    a[276:294]=a[277:292]+[a[293],a[292],a[276]]
    return a

def guard_rows(data,refs):
    assert len(data)==1228 and len(refs)==8
    out=[]
    for hi,lo,pos,name,val in RIBBON_LITERALS:
        for at,kind in ((hi,'HI'),(lo,'LO')):
            raw=int.from_bytes(data[at:at+4],'big');rel='R_MIPS_'+kind+'16'
            assert refs[at]==[(rel,'.rodata')] and raw&0xffff==(pos if at==lo else 0)
            out.append(f'{OWNER},{FN},0x{at:03X},0x{raw:08X},0x{raw&0xffff0000:08X},{rel}:.rodata,{rel}:{name},Bind ribbon threshold to its original data owner,,,false')
    orig=list(struct.unpack('>307I',data));norm=normalize(orig)
    for i,(a,b) in enumerate(zip(orig,norm)):
        if a==b:continue
        assert i*4 not in refs
        reason=('Hoist ribbon stride across the length test and preserve its target' if i<126 else
                'Hoist ribbon scale across the normal test and preserve its target' if 265<=i<=272 else
                'Schedule ribbon return after the last joint store' if 276<=i<=293 else
                'Swap v0 and v1 for ribbon cursor and joint pointers')
        out.append(f'{OWNER},{FN},0x{i*4:03X},0x{a:08X},0x{b:08X},-,-,{reason},,,false')
    assert len(out)==64
    return ('\n'.join(out)+'\n').encode()

def main():
    dest=O/'qualification-v31.json';assert not dest.exists()
    assert json.loads((O/'map-v2.json').read_bytes())['passed']
    paths=evaluate(O/'selected-v29.c','selected-v31',True)
    text=(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN)
    original=assemble(text,'original-v31')
    truth,trefs=payload(original,FN);padded=paths['padded'];data,refs=payload(RAW,FN)
    assert payload(RAW,'func_151CFA4C')==payload(BEFORE,'func_151CFA4C')
    assert (truth,trefs)==payload(padded,FN)
    assert len(trefs)==len(refs)==8 and len(data)==len(truth)==1228
    actual=ribbon_words(data,refs);original_words=bound_blob(truth,trefs,SYMBOLS)
    assert struct.pack('>307I',*original_words)==(O/'original-target.bin').read_bytes()
    assert sum(a!=b for a,b in zip(actual,original_words))==60 and normalize(actual)==list(original_words)
    check_pool(RAW)
    def emit(obj,override=None,guard=GUARDS):
        return pg.emit_padded_assembly(obj,B/'conker/asm/1FA770.s',filename=OWNER,word_patches_path=guard,function_objects=override)
    ref=assemble(emit(BEFORE,{FN:original},BEFORE_GUARDS),'reference-v31')
    fit=assemble(emit(RAW),'selected-v31-generated')
    assert ref.read_bytes()==fit.read_bytes()==padded.read_bytes()
    layout=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'layout-v31')
    assert identities(layout)==identities(fit)
    assert same_functions(BEFORE,RAW,(FN,))==51
    assert same_functions(B/('conker/build/'+SOURCE+'.o'),ref,(FN,))==51
    assert normalized_pools(ref)==normalized_pools(O/'baseline-v4-padded.o')
    out,fs,_=parse_object(fit)
    assert fs[FN]['size']==1228 and fs[FN]['value']+1228==fs['func_151CF120']['value'],(fs[FN],len(out))
    old=list(csv.DictReader(BEFORE_GUARDS.read_text().splitlines()));assert not any(r['function']==FN for r in old)
    extra=guard_rows(data,refs)
    assert GUARDS.read_bytes()==BEFORE_GUARDS.read_bytes()+extra
    # Each stale expected value must stop the padder before assembly.
    lines=extra.decode().splitlines()
    for i,row in enumerate(lines):
        fields=row.split(',');fields[3]=f'0x{int(fields[3],16)^1:08X}'
        broken=lines.copy();broken[i]=','.join(fields)
        test=O/f'stale-v31-{i}.csv';assert not test.exists()
        test.write_bytes(BEFORE_GUARDS.read_bytes()+('\n'.join(broken)+'\n').encode())
        try:emit(RAW,guard=test)
        except ValueError as err:assert 'stale word patch for '+FN in str(err),err
        else:raise AssertionError(row)
    for i in (1,2):assert not (O/f'selected-v31-stage{i}.log').read_bytes()
    def warnings(name):
        s=(O/(name+'-stage0.log')).read_text()
        import re
        assert s.count('cfe:')==s.count('Warning 712:')==6
        return re.sub(r'Warning 712: [^\n]*?, line \d+:','Warning 712:',s)
    assert warnings('baseline-v4')==warnings('selected-v31')
    row=dict(passed=True,original_substitution_whole_object_equal=True,both_padders_checked=True,owner_functions=52,unchanged_neighbors=51,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=64,direct=247,literal_bindings=4,register_and_schedule_words=60,stale_controls=len(lines),normalized_words=307,frame=176,alignment_words=0,exact_original_binding_count=len(trefs),raw_and_padded_equal=False,preexisting_pointer_warnings=6,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
