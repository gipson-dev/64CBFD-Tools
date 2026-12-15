from tools.experiments.game_motion_trail_151cde20_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'selected-v31-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x151CDE20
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



def motion_order():
    """Source instruction for each emitted position. -1 denotes a GBI cursor copy."""
    order=list(range(404))
    order[1],order[11:15]=14,[1,11,12,13]
    order[35:52]=[37,35,36,40,38,39,43,44,45,41,42,48,49,50,51,46,47]
    order[85],order[133],order[134],order[137]=133,134,137,85
    order[153:185]=[184]+list(range(153,184))
    order[245]=286
    order[283:343]=[312,313,283,284,285,287,288,289,291,292,293,294,295,290,296,297,298,299,300,301,-1,302,303,304,305,306,307,308,309,310,311,314,315,316,317,318,319,320,321,322,323,-1,324,325,328,326,327,-1,329,330,334,331,332,336,333,335,245,338,339,340,341,342,337]
    assert sorted(i for i in order if i>=0)==list(range(404))
    assert [i for i,x in enumerate(order) if x==-1]==[303,324,330]
    return order

def normalize(words):
    """Schedule the view offsets and materialize one GBI cursor per command."""
    assert len(words)==404
    raw=list(words)
    # The two early exits jump past all three copies. The loop crosses
    # them backwards. Moving the source pointer setup out of the branch
    # delay slot moves the short seam branch one word relative to its end.
    for i,extra in ((21,3),(33,3),(341,1),(389,-3)):
        assert raw[i]>>26 in (4,5,21)
        raw[i]+=extra
    # Commute the unsigned address addition for the live endpoint.
    assert raw[104]>>26==0 and raw[104]&63==33
    raw[104]=(raw[104]&~0x3ff0000)|((raw[104]>>21&31)<<16)|((raw[104]>>16&31)<<21)
    # The second word of gSPVertex uses the captured base at +4 instead
    # of the advanced cursor at -4. The other two packets also save S3.
    assert raw[325]>>26==43 and raw[325]&65535==0xfffc
    raw[325]=(raw[325]&0xffff0000)|4
    w=[raw[j] if j!=-1 else 0 for j in motion_order()]
    for i,dest in ((303,2),(324,3),(330,4)):
        w[i]=(19<<21)|(dest<<11)|37  # or dest,s3,zero
    # The four single-precision width products at 148, 151, 243 and
    # 246 exchange input fields as well as register names. The source
    # and original put the width first. IDO commutes these multiplies.
    # Register role changes after scheduling, checked by field and use.
    roles=[
        (11, 23, 17, [2, 8]),
        (16, 23, 17, [3, 18, 137]),
        (16, 6, 25, [23, 26]),
        (11, 25, 9, [26]),
        (21, 25, 9, [27]),
        (16, 9, 10, [32, 37]),
        (16, 20, 2, [34, 43, 46, 47, 59]),
        (16, 10, 3, [35]),
        (21, 10, 3, [38]),
        (21, 20, 2, [42, 43]),
        (11, 20, 2, [42]),
        (16, 9, 12, [74, 322, 359, 360]),
        (16, 10, 13, [75, 82]),
        (11, 24, 10, [77, 97, 100, 101]),
        (21, 24, 10, [78, 100]),
        (21, 9, 12, [82, 325]),
        (16, 11, 14, [83, 378]),
        (21, 11, 14, [86, 380, 382, 384]),
        (16, 12, 15, [86]),
        (21, 12, 15, [87]),
        (16, 13, 24, [96, 391, 392]),
        (21, 13, 24, [98, 102, 106]),
        (16, 15, 9, [99, 102]),
        (16, 24, 10, [101, 104]),
        (11, 3, 6, [104, 120, 376]),
        (11, 25, 11, [115]),
        (21, 25, 11, [118]),
        (11, 9, 11, [118]),
        (16, 9, 11, [119]),
        (11, 10, 11, [119]),
        (16, 10, 11, [120]),
        (21, 3, 6, [121, 124, 126, 145, 178, 191, 219, 232, 334, 377, 381, 383]),
        (16, 11, 12, [122]),
        (21, 11, 12, [123, 125, 127]),
        (11, 13, 15, [128]),
        (21, 13, 15, [129]),
        (11, 24, 15, [130]),
        (16, 24, 15, [131, 179]),
        (16, 12, 10, [133, 134, 138, 173, 175, 191, 192, 205]),
        (21, 12, 10, [134, 209]),
        (16, 10, 9, [136, 139, 188, 207, 209]),
        (11, 4, 2, [137]),
        (21, 4, 2, [138, 146]),
        (11, 4, 0, [148]),
        (16, 0, 4, [148]),
        (16, 15, 14, [150, 181, 183, 198, 199]),
        (11, 6, 0, [151]),
        (16, 0, 6, [151]),
        (16, 24, 2, [153, 218]),
        (16, 13, 12, [160, 162, 196, 211]),
        (21, 15, 14, [162, 203]),
        (16, 9, 24, [166, 168, 184, 201, 203]),
        (16, 14, 13, [176, 193, 214, 216]),
        (21, 14, 13, [177, 194]),
        (21, 24, 15, [183]),
        (21, 9, 24, [185]),
        (21, 10, 9, [189]),
        (21, 13, 12, [198, 216]),
        (16, 9, 15, [217, 234, 277, 298, 300]),
        (21, 9, 15, [218, 235, 278]),
        (16, 10, 25, [220, 265, 282, 372]),
        (16, 25, 14, [222, 224, 237, 238, 259, 279, 306, 308]),
        (21, 10, 25, [224, 266, 285]),
        (16, 12, 9, [225, 249, 251, 287]),
        (21, 12, 9, [226, 289]),
        (16, 11, 10, [227, 244, 270, 272, 289, 290, 356, 357]),
        (21, 11, 10, [228, 251, 294, 296, 300, 302, 308, 310, 311, 313, 316, 318, 319, 358, 360]),
        (16, 14, 11, [229, 268]),
        (21, 14, 11, [230, 272]),
        (16, 24, 12, [231, 253, 275]),
        (21, 24, 12, [233, 257, 276]),
        (16, 15, 24, [236, 262, 264, 280, 281]),
        (21, 15, 24, [237]),
        (11, 16, 0, [243]),
        (16, 0, 16, [243]),
        (16, 10, 2, [245, 302]),
        (11, 18, 0, [246]),
        (16, 0, 18, [246]),
        (21, 25, 14, [264, 281]),
        (16, 25, 24, [283, 284, 331, 362, 363]),
        (21, 25, 24, [284]),
        (16, 24, 13, [296, 320, 358]),
        (16, 14, 9, [314, 316, 353, 354]),
        (16, 13, 11, [317, 319, 355]),
        (21, 19, 2, [321, 326]),
        (21, 19, 3, [328, 329]),
        (21, 19, 4, [331, 332]),
        (11, 2, 5, [336]),
        (16, 2, 5, [342]),
        (21, 2, 5, [343]),
        (16, 10, 14, [349]),
        (21, 10, 14, [352, 354]),
        (16, 12, 25, [352]),
        (21, 12, 25, [353, 370]),
        (21, 13, 11, [356]),
        (21, 24, 13, [359]),
        (11, 12, 25, [369]),
        (11, 14, 25, [370]),
        (16, 14, 25, [371]),
        (11, 10, 25, [371]),
        (11, 13, 9, [373]),
        (21, 13, 9, [374]),
        (11, 24, 9, [374]),
        (16, 24, 9, [375]),
        (16, 25, 13, [381, 382]),
        (16, 10, 15, [387, 388]),
    ]
    for shift,old,new,uses in roles:
        for i in uses:
            assert w[i]>>shift&31==old,(i,shift,old)
            w[i]^=(old^new)<<shift
    return w

def guard_rows(data,refs):
    assert hashlib.sha256(data).hexdigest()=='4258d58c73ea174fd0c3e6eee38e38f9c659bb6c7851542684078a0c301210ed'
    raw=struct.unpack('>404I',data)
    norm=normalize(raw);out=[];order=motion_order()
    def ref(i):
        rows=refs.get(4*i,[])
        assert len(rows)<=1
        return ':'.join(rows[0]) if rows else '-'
    for i,j in enumerate(k for k,v in enumerate(order) if v!=-1):
        word,after=raw[i],norm[j]
        a,b=ref(i),ref(order[j])
        insert=j+1<len(order) and order[j+1]==-1
        if word==after and a==b and not insert:continue
        suffix=',,'
        if insert:
            suffix=f',0x{norm[j+1]:08X},-'
            note='Capture the motion display cursor before advancing'
        elif i in (21,33,341,389):note='Adjust motion branch for display cursor copies and seam scheduling'
        elif i==325:note='Store the vertex address from the saved display cursor'
        elif i==104:note='Commute the unsigned live endpoint address calculation'
        elif a!='-' or b!='-':note='Preserve motion symbol bindings across independent address setup'
        elif j!=order[j]+sum(k<j for k in (303,324,330)):note='Schedule independent motion sample and display operations'
        else:note='Align motion trail register allocation'
        out.append(f'{OWNER},{FN},0x{i*4:03X},0x{word:08X},0x{after:08X},{a},{b},{note}{suffix},false')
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
    assert len(trefs)==len(refs)==18 and len(data)==1616 and len(truth)==1628
    actual=motion_words(data,refs);original_words=bound_blob(truth,trefs,SYMBOLS)
    assert struct.pack('>407I',*original_words)==(O/'original-target.bin').read_bytes()
    assert sum(a!=b for a,b in zip(actual,original_words))==287 and normalize(actual)==list(original_words)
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
    assert fs[FN]['size']==1628 and fs[FN]['value']+1628==fs['func_151CE47C']['value'],(fs[FN],len(out))
    old=list(csv.DictReader(BEFORE_GUARDS.read_text().splitlines()));assert not any(r['function']==FN for r in old)
    extra=guard_rows(data,refs)
    assert GUARDS.read_bytes()==BEFORE_GUARDS.read_bytes()+extra
    # Each stale expected value must stop the padder before assembly.
    lines=extra.decode().splitlines()
    test=O/'stale-v31.csv';assert not test.exists()
    receipts=[]
    rows=BEFORE_GUARDS.read_bytes().splitlines(keepends=True)
    owner_prefix=rows[0]+b''.join(x for x in rows[1:]if x.startswith(OWNER.encode()+b','))
    assert len(owner_prefix.splitlines())==981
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
    assert len({r['probe_SHA256']for r in receipts})==257
    (O/'stale-receipts-v31.json').write_text(json.dumps(receipts,indent=2)+'\n')
    for i in (1,2):assert not (O/f'selected-v31-stage{i}.log').read_bytes()
    def warnings(name):
        s=(O/(name+'-stage0.log')).read_text()
        import re
        assert s.count('cfe:')==s.count('Warning 712:')==6
        return re.sub(r'Warning 712: [^\n]*?, line \d+:','Warning 712:',s)
    assert warnings('baseline-v4')==warnings('selected-v31')
    row=dict(passed=True,original_substitution_whole_object_equal=True,both_padders_checked=True,owner_functions=52,unchanged_neighbors=51,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=257,direct=147,unaligned_direct=117,literal_bindings=0,word_replacements=257,insertions=3,stale_controls=len(lines),normalized_words=407,frame=192,alignment_words=0,exact_original_binding_count=len(trefs),raw_and_padded_equal=False,preexisting_pointer_warnings=6,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
