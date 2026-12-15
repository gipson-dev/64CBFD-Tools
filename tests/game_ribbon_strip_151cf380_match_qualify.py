from tools.experiments.game_ribbon_strip_151cf380_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'selected-v31-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x151CF380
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



def normalize(words):
    """Rename the live roles, commute four address sums and reschedule independent work."""
    assert len(words)==304
    w=list(words)
    def rename(field,old,new,indices):
        for i in indices:
            assert w[i]>>field&31==old,(i,field,old,hex(w[i]))
            w[i]^=(old^new)<<field
    rs,rt,rd,fd=21,16,11,6
    # Save cursor and actor in opposite saved registers until setup has returned.
    w[6],w[7]=w[7],w[6]
    rename(rd,17,16,[6]);rename(rd,16,17,[7])
    rename(rs,16,17,[11,14,17,21,24,27,30,71,77,82,257,258,260,294])
    rename(rs,17,16,[16,29,43])
    rename(rt,9,8,[21,31,72])
    rename(rt,6,14,[27,30,33]);rename(rd,14,15,[33]);rename(rs,14,15,[34])
    rename(rt,15,24,[38,40]);rename(rt,24,25,[39,41])
    # Current and previous index, stride, display cursor, first index.
    rename(rt,7,5,[71,74,77,78]);rename(rd,7,5,[190])
    rename(rs,7,5,[74,75,78,79,84,261,263,295])
    rename(rt,5,4,[79,82,83,193,258,259])
    rename(rs,5,4,[80,83,97,190,193,256,259,267])
    rename(rt,8,7,[76,84,97,263,267])
    rename(rd,6,16,[73]);rename(rs,6,16,[192,249,250,253,297]);rename(rt,6,16,[249,253])
    rename(rt,3,2,[257,260,261,294,295])
    # Stack addresses for the four aggregate copies.
    for i,old,new,uses in [(85,10,13,[99,101,103,268,270,274]),(86,11,31,[107,109,289,292]),
                           (87,12,18,[114,117,120,276,278,280]),(88,13,9,[122,124,282,284])]:
        rename(rt,old,new,[i]);rename(rs,old,new,uses)
    for i,old,new,ori,store in [(89,18,12,98,255),(90,17,11,93,254),(91,31,10,92,247)]:
        rename(rt,old,new,[i,ori,store]);rename(rs,old,new,[ori])
    rename(rd,4,3,[95,265])
    rename(rs,4,3,[96,100,102,104,108,111,112,113,266,269,271,285,290])
    for i in (95,106,265,273):
        assert w[i]>>26==0 and w[i]&63==33 and w[i]>>16&31==9
        src=w[i]>>21
        rename(rs,src,8,[i]);rename(rt,9,src,[i])
    # Swap the scalar and the initial X product in the FP register file.
    rename(rt,16,14,[112,116,119]);rename(fd,14,16,[116]);rename(rt,14,16,[134,162])
    # Unfold the shared offset-field address, now that A2 is free.
    assert w[281]==0x8c410018 and w[283]==0x8c58001c
    addr=(9<<26)|(2<<21)|(6<<16)|(w[281]&65535)
    rename(rs,2,6,[281,283])
    for i in (281,283):w[i]-=24
    # Relocate just the branches crossing that extra word.
    for i in (15,28,261,295):
        dist=(w[i]&65535)-65536*bool(w[i]&32768)
        target=i+1+dist
        assert (i<=275)!=(target<=275)
        w[i]+=(target>275)-(i>275)
    for start,order in [(105,[112,111,113,107,108,105,106,109,110,116,114,115,119,117,118]),
                        (122,[126,125,130,122,123,129,124,127,128,133,132,131]),
                        (282,[287,286,288,282,283,291,284,285,293,289,290,292])]:
        assert sorted(order)==list(range(start,start+len(order)))
        w[start:start+len(order)]=[w[i] for i in order]
    w.insert(276,addr)
    return w

def guard_rows(data,refs):
    assert hashlib.sha256(data).hexdigest()=='8659f2f6a21e60f410f23e567cf059aaef26ccbdf8daafc948baf4828b53ba61'
    raw=struct.unpack('>304I',data)
    norm=normalize(raw);out=[]
    for i,word in enumerate(raw):
        after=norm[i+(i>275)]
        if word==after and i!=275:continue
        assert 4*i not in refs
        suffix=',,'
        if i==275:
            note='Materialize the ribbon offset address shared by the two field loads'
            suffix=f',0x{norm[276]:08X},-'
        elif i in (15,28,261,295):note='Relocate ribbon branch across the shared offset address'
        elif i in (281,286):note='Use the shared ribbon offset base'
        elif i in (95,111,265,273):note='Commute the sample address sum and align register roles'
        elif 105<=i<120 or 122<=i<=133 or 282<=i<=293:note='Reschedule independent ribbon loads and products with their register roles'
        else:note='Align ribbon register allocation'
        out.append(f'{OWNER},{FN},0x{i*4:03X},0x{word:08X},0x{after:08X},-,-,{note}{suffix},false')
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
    assert len(trefs)==len(refs)==9 and len(data)==1216 and len(truth)==1220
    actual=ribbon_words(data,refs);original_words=bound_blob(truth,trefs,SYMBOLS)
    assert struct.pack('>305I',*original_words)==(O/'original-target.bin').read_bytes()
    assert sum(a!=b for a,b in zip(actual,original_words))==135 and normalize(actual)==list(original_words)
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
    assert fs[FN]['size']==1220 and fs[FN]['value']+1220==fs['func_151CF844']['value'],(fs[FN],len(out))
    old=list(csv.DictReader(BEFORE_GUARDS.read_text().splitlines()));assert not any(r['function']==FN for r in old)
    extra=guard_rows(data,refs)
    assert GUARDS.read_bytes()==BEFORE_GUARDS.read_bytes()+extra
    # Each stale expected value must stop the padder before assembly.
    lines=extra.decode().splitlines()
    test=O/'stale-v31.csv';assert not test.exists()
    receipts=[]
    rows=BEFORE_GUARDS.read_bytes().splitlines(keepends=True)
    owner_prefix=rows[0]+b''.join(x for x in rows[1:]if x.startswith(OWNER.encode()+b','))
    assert len(owner_prefix.splitlines())==646
    for i,row in enumerate(lines):
        fields=row.split(',');fields[3]=f'0x{int(fields[3],16)^1:08X}'
        broken=lines.copy();broken[i]=','.join(fields)
        probe=owner_prefix+('\n'.join(broken)+'\n').encode()
        test.write_bytes(probe)
        digest=hashlib.sha256(probe).hexdigest();assert sha(test)==digest
        try:emit(RAW,guard=test)
        except ValueError as err:assert 'stale word patch for '+FN in str(err),err
        else:raise AssertionError(row)
        receipts.append(dict(offset=fields[2],stale_expected=fields[3],probe_SHA256=digest,rejected=True))
    assert len({r['probe_SHA256']for r in receipts})==127
    (O/'stale-receipts-v31.json').write_text(json.dumps(receipts,indent=2)+'\n')
    for i in (1,2):assert not (O/f'selected-v31-stage{i}.log').read_bytes()
    def warnings(name):
        s=(O/(name+'-stage0.log')).read_text()
        import re
        assert s.count('cfe:')==s.count('Warning 712:')==6
        return re.sub(r'Warning 712: [^\n]*?, line \d+:','Warning 712:',s)
    assert warnings('baseline-v4')==warnings('selected-v31')
    row=dict(passed=True,original_substitution_whole_object_equal=True,both_padders_checked=True,owner_functions=52,unchanged_neighbors=51,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=127,direct=178,unaligned_direct=169,literal_bindings=0,word_replacements=126,insertions=1,stale_controls=len(lines),normalized_words=305,frame=160,alignment_words=0,exact_original_binding_count=len(trefs),raw_and_padded_equal=False,preexisting_pointer_warnings=6,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
