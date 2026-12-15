from tools.experiments.game_trail_append_151d15d0_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'selected-v31-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x151D15D0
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
    """Reassign only GPR fields in the joint path. The return value outlives that path."""
    a=list(words);assert len(a)==235
    assert (a[11],a[14])==(0x24090028,0x44809000)
    a[11],a[14]=a[14],a[11]
    # Explicit operand fields, never immediate, FPR, branch displacement or opcode bits.
    uses={130:(16,),131:(16,21),132:(16,),133:(11,),134:(21,),135:(16,21),136:(16,),
          137:(16,21),138:(16,),139:(11,),140:(16,21),141:(16,),142:(11,),143:(21,),
          144:(16,21),145:(16,),146:(16,21),147:(16,),148:(11,),149:(16,21),
          150:(16,),151:(16,),165:(21,),167:(11,),168:(21,),174:(21,),176:(21,),
          180:(21,),184:(11,),185:(21,),191:(21,),222:(21,),225:(21,),228:(21,),229:(21,)}
    for i,fields in uses.items():
        for shift in fields:
            assert (a[i]>>shift)&31 in (2,3)
            a[i]^=1<<shift
    # Move li v0,1 after the last store through the renamed previous pointer.
    assert a[214]==0x24020001 and a[224]==0x10000006 and a[225]==0xac4d0024
    a[214:226]=a[215:224]+[a[225],a[224],a[214]]
    return a

def guard_rows(data,refs):
    assert len(data)==940 and len(refs)==7
    out=[]
    for hi,lo,pos,name,val in TRAIL_LITERALS:
        for at,kind in ((hi,'HI'),(lo,'LO')):
            raw=int.from_bytes(data[at:at+4],'big');rel='R_MIPS_'+kind+'16'
            assert refs[at]==[(rel,'.rodata')] and raw&0xffff==(pos if at==lo else 0)
            out.append(f'{OWNER},{FN},0x{at:03X},0x{raw:08X},0x{raw&0xffff0000:08X},{rel}:.rodata,{rel}:{name},Bind trail literal to its original data owner,,,false')
    orig=list(struct.unpack('>235I',data));norm=normalize(orig)
    for i,(a,b) in enumerate(zip(orig,norm)):
        if a==b:continue
        assert i*4 not in refs
        reason=('Schedule independent trail stride and floating zero' if i<15 else
                'Schedule trail return after the last joint store' if 214<=i<=225 else
                'Swap v0 and v1 for the trail cursor and joint pointers')
        out.append(f'{OWNER},{FN},0x{i*4:03X},0x{a:08X},0x{b:08X},-,-,{reason},,,false')
    assert len(out)==50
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
    assert len(trefs)==len(refs)==7 and len(data)==len(truth)==940
    actual=trail_words(data,refs);original_words=bound_blob(truth,trefs,SYMBOLS)
    assert struct.pack('>235I',*original_words)==(O/'original-target.bin').read_bytes()
    assert sum(a!=b for a,b in zip(actual,original_words))==46 and normalize(actual)==list(original_words)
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
    assert fs[FN]['size']==940 and fs[FN]['value']+940==fs['func_151D197C']['value'],(fs[FN],len(out))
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
    row=dict(passed=True,original_substitution_whole_object_equal=True,both_padders_checked=True,owner_functions=52,unchanged_neighbors=51,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=50,direct=189,literal_bindings=4,register_and_schedule_words=46,stale_controls=len(lines),normalized_words=235,frame=120,alignment_words=0,exact_original_binding_count=len(trefs),raw_and_padded_equal=False,preexisting_pointer_warnings=6,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
