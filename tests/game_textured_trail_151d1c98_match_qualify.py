from tools.experiments.game_textured_trail_151d1c98_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'selected-v31-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x151D1C98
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
    """Recreate the saved roles, sample addressing and independent scheduling in the trail."""
    assert len(words)==361
    # Two initial samples each have two equivalent pointer sums emitted by IDO.
    # Share their addresses. SP+228 is unchanged by the two 12-byte copies to
    # SP+204 and SP+216, so reload it at both uses instead of caching it in t1.
    assert words[98]==0x8fa900e4
    for i,j in ((108,110),(132,134)):
        a,b=words[i],words[j]
        assert a>>26==b>>26==0 and a&63==b&63==33
        assert (a>>21&31,a>>16&31)==(b>>16&31,b>>21&31)
    # Index lists are source instruction numbers. -1 restores the latency nop
    # between mfc1 and the first vertex Y store. No control transfer moves.
    order=list(range(361))
    order[1],order[5]=5,1
    order[98:168]=[99, 101, 102, 103, 104, 105, 106, 111, 107, 108, 109, 100, 112, 113, 114, 115, 116, 98, 117, 120, 118, 119, 122, 121, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 135, 136, 137, 138, 139, 140, 98, 141, 143, 145, 144, 146, 147, 142, 148, 149, 151, 150, 158, 154, 155, 156, 152, 157, 153, 165, 159, -1, 162, 163, 160, 161, 166, 167, 164]
    order[319:342]=[338, 319, 320, 321, 322, 323, 324, 339, 325, 327, 328, 326, 330, 329, 331, 340, 341, 334, 333, 332, 335, 336, 337]
    assert sorted(set(range(361))-set(order))==[110,134]
    assert order.count(98)==2 and order.count(-1)==1
    w=[words[j] if j!=-1 else 0 for j in order]
    for i in (107,131,317):
        assert w[i]>>26==0 and w[i]&63==33
        w[i]=(w[i]&~0x3ff0000)|((w[i]>>21&31)<<16)|((w[i]>>16&31)<<21)
    # Register fields after scheduling, grouped by field shift, IDO register,
    # original register and use sites. No opcode, immediate or binding edits.
    roles = [
        (11, 17, 16, [2, 8]),
        (16, 17, 16, [3, 22, 40, 60]),
        (11, 16, 17, [6]),
        (21, 16, 17, [28, 45, 51]),
        (16, 6, 8, [33, 36]),
        (16, 21, 30, [34]),
        (11, 10, 9, [36]),
        (21, 10, 9, [38]),
        (16, 11, 10, [41, 48, 196, 315]),
        (16, 12, 11, [46, 50, 202, 294, 295]),
        (16, 13, 12, [47, 49, 321, 322]),
        (21, 17, 16, [70, 81]),
        (16, 24, 8, [75]),
        (16, 25, 9, [76, 83, 238]),
        (11, 14, 24, [78]),
        (21, 14, 24, [79, 211, 331]),
        (21, 24, 8, [83]),
        (16, 10, 11, [98, 226, 228]),
        (16, 30, 23, [100, 105, 285]),
        (16, 23, 22, [101, 104, 284]),
        (16, 22, 21, [102, 103, 277]),
        (21, 22, 21, [103]),
        (21, 23, 22, [104]),
        (21, 30, 23, [105]),
        (11, 3, 10, [106]),
        (21, 21, 30, [107, 131, 317, 334]),
        (16, 3, 10, [107]),
        (11, 11, 3, [107]),
        (21, 11, 3, [108, 111, 113]),
        (16, 12, 10, [109]),
        (21, 10, 11, [110, 112, 114]),
        (16, 9, 15, [115, 139]),
        (21, 2, 3, [116, 117, 119, 120, 122]),
        (21, 9, 15, [118, 147]),
        (16, 15, 24, [118, 121]),
        (16, 0, 2, [119, 123, 125]),
        (6, 2, 12, [123]),
        (6, 12, 14, [125]),
        (11, 8, 5, [126, 128]),
        (16, 8, 5, [127, 173, 203]),
        (11, 24, 25, [127]),
        (21, 24, 25, [128, 303]),
        (11, 5, 9, [130]),
        (16, 5, 9, [131]),
        (11, 10, 2, [131]),
        (21, 10, 2, [132, 134, 136]),
        (21, 12, 10, [133, 135, 137]),
        (16, 13, 11, [134, 135]),
        (16, 10, 12, [140, 240]),
        (16, 2, 12, [141, 182]),
        (21, 6, 2, [142, 143, 144, 146, 148]),
        (16, 14, 13, [146]),
        (16, 15, 14, [147, 155, 268]),
        (16, 12, 9, [149, 152, 317]),
        (21, 10, 12, [152, 241]),
        (21, 14, 13, [155]),
        (16, 2, 3, [158, 175, 205]),
        (16, 14, 11, [159, 161, 245]),
        (16, 12, 14, [165, 186, 188, 197]),
        (16, 11, 24, [167]),
        (16, 25, 14, [169, 171, 296, 334]),
        (21, 11, 24, [171]),
        (16, 12, 25, [172]),
        (21, 12, 25, [173]),
        (16, 13, 9, [174]),
        (21, 13, 9, [175]),
        (16, 14, 12, [176, 263, 265]),
        (21, 14, 12, [177]),
        (16, 15, 10, [178, 293]),
        (21, 15, 10, [179, 294]),
        (16, 24, 11, [181]),
        (21, 24, 11, [183]),
        (16, 25, 15, [183, 184]),
        (21, 25, 15, [188]),
        (16, 14, 8, [190, 278]),
        (16, 13, 25, [192, 194, 275, 276]),
        (21, 14, 8, [194, 281]),
        (16, 24, 12, [199, 201]),
        (21, 11, 10, [201, 320, 322, 324]),
        (21, 12, 11, [203]),
        (16, 25, 13, [204, 272]),
        (21, 25, 13, [205, 273]),
        (16, 10, 14, [206]),
        (21, 10, 14, [207]),
        (16, 13, 15, [208]),
        (21, 13, 15, [209]),
        (16, 14, 24, [210, 300, 301, 327]),
        (16, 15, 25, [211, 212]),
        (16, 11, 9, [219, 221]),
        (16, 11, 25, [236]),
        (21, 11, 25, [237]),
        (21, 25, 9, [239]),
        (16, 13, 10, [242]),
        (21, 13, 10, [243]),
        (21, 14, 11, [247]),
        (16, 15, 13, [247, 248]),
        (16, 11, 15, [250, 252]),
        (21, 15, 13, [252]),
        (16, 10, 8, [254]),
        (21, 10, 8, [258]),
        (16, 24, 10, [260]),
        (21, 24, 10, [265]),
        (21, 15, 14, [269]),
        (16, 12, 15, [270]),
        (21, 12, 15, [271]),
        (16, 10, 24, [274]),
        (21, 10, 24, [275]),
        (16, 24, 9, [281, 282]),
        (16, 11, 12, [292]),
        (21, 11, 12, [293, 295]),
        (21, 25, 14, [297]),
        (16, 10, 15, [297, 298, 325]),
        (21, 10, 15, [299, 301, 328]),
        (16, 24, 25, [302, 328, 331]),
        (16, 15, 8, [303, 304]),
        (11, 12, 9, [316]),
        (11, 25, 14, [326]),
        (11, 11, 13, [334]),
        (21, 11, 13, [335]),
        (11, 15, 8, [340]),
        (21, 15, 8, [341]),
    ]
    for shift,old,new,uses in roles:
        for i in uses:
            assert w[i]>>shift&31==old,(i,shift,old)
            w[i]^=(old^new)<<shift
    return w

def guard_rows(data,refs):
    assert hashlib.sha256(data).hexdigest()=='167627e5328e882b21eca5fe8f69363b82da2040d696379bbc35892b29d3f802'
    raw=struct.unpack('>361I',data)
    norm=normalize(raw);out=[]
    for i,(word,after) in enumerate(zip(raw,norm)):
        if word==after:continue
        assert 4*i not in refs
        if i in (1,5):note='Exchange independent saved register stores'
        elif i in (107,131,317):note='Align commutative trail sample address and register roles'
        elif i in (115,139):note='Reload unchanged trail state at point of use'
        elif i==160:note='Preserve mfc1 latency before trail vertex Y store'
        elif 98<=i<168:note='Share trail sample addresses and schedule position and level calculations'
        elif 319<=i<342:note='Schedule independent trail index and level products'
        else:note='Align trail register allocation'
        out.append(f'{OWNER},{FN},0x{i*4:03X},0x{word:08X},0x{after:08X},-,-,{note},,,false')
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
    assert len(trefs)==len(refs)==12 and len(data)==1444 and len(truth)==1444
    actual=trail_words(data,refs);original_words=bound_blob(truth,trefs,SYMBOLS)
    assert struct.pack('>361I',*original_words)==(O/'original-target.bin').read_bytes()
    assert sum(a!=b for a,b in zip(actual,original_words))==208 and normalize(actual)==list(original_words)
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
    assert fs[FN]['size']==1444 and fs[FN]['value']+1444==fs['func_151D223C']['value'],(fs[FN],len(out))
    old=list(csv.DictReader(BEFORE_GUARDS.read_text().splitlines()));assert not any(r['function']==FN for r in old)
    extra=guard_rows(data,refs)
    assert GUARDS.read_bytes()==BEFORE_GUARDS.read_bytes()+extra
    # Each stale expected value must stop the padder before assembly.
    lines=extra.decode().splitlines()
    test=O/'stale-v31.csv';assert not test.exists()
    receipts=[]
    rows=BEFORE_GUARDS.read_bytes().splitlines(keepends=True)
    owner_prefix=rows[0]+b''.join(x for x in rows[1:]if x.startswith(OWNER.encode()+b','))
    assert len(owner_prefix.splitlines())==773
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
    assert len({r['probe_SHA256']for r in receipts})==208
    (O/'stale-receipts-v31.json').write_text(json.dumps(receipts,indent=2)+'\n')
    for i in (1,2):assert not (O/f'selected-v31-stage{i}.log').read_bytes()
    def warnings(name):
        s=(O/(name+'-stage0.log')).read_text()
        import re
        assert s.count('cfe:')==s.count('Warning 712:')==6
        return re.sub(r'Warning 712: [^\n]*?, line \d+:','Warning 712:',s)
    assert warnings('baseline-v4')==warnings('selected-v31')
    row=dict(passed=True,original_substitution_whole_object_equal=True,both_padders_checked=True,owner_functions=52,unchanged_neighbors=51,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=208,direct=153,unaligned_direct=153,literal_bindings=0,word_replacements=208,insertions=0,stale_controls=len(lines),normalized_words=361,frame=232,alignment_words=0,exact_original_binding_count=len(trefs),raw_and_padded_equal=False,preexisting_pointer_warnings=6,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
