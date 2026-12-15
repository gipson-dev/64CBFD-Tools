from tools.experiments.game_actor_ribbon_151d014c_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
RAW=O/'selected-v31-owner.o';BEFORE=O/'baseline-v4-owner.o';ENTRY=0x151D014C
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



def ribbon_order():
    # Restore two latency nops, reload and recompute two edge components,
    # and carry the phase in a separate register. Drop two spill pairs, a
    # redundant cursor load and the second conversion of the far texture T.
    order=[
        0, 4, 2, 3, 1, 5, 7, 6, 8, 9, 10, 11, 12, 13, 14, 15,
        16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31,
        32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47,
        48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63,
        64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79,
        80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95,
        96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111,
        112, 113, 114, 115, 116, 118, 117, 119, 120, 121, 122, 123, 124, 125, 126, 127,
        128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143,
        144, 145, 146, 147, 148, 150, 149, 151, 153, 154, 155, 156, 157, 158, 159, 160,
        161, 162, 163, 164, 165, 167, 168, 169, 170, 171, 172, 173, 174, 175, 176, 177,
        249, 178, 179, 180, 181, 166, 183, 172, 185, 184, 187, 188, 189, 190, 191, 192,
        193, 194, 195, 196, 197, 198, 199, 200, 201, 202, 204, 206, 209, 208, 193, 210,
        207, 211, 212, 213, 214, 215, 216, 217, 218, 219, 220, 221, 222, 223, 224, 225,
        226, 227, 228, 229, 230, 231, 232, 233, 234, 235, 236, 237, 238, 239, 240, 241,
        242, 243, 244, 245, 246, 247, 248, 152, 250, 251, 252, 253, 254, 255, 256, 257,
        258, 259, 260, 261, 262, 263, 264, 265, 266, 267, 268, 269, 270, 271, 272, 273,
        274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 284, 285, 286, 287, 288, 289,
        290, 293, 291, 294, 292, 295, 296, 297, 298, 299, 300, 301, 302, 303, 304, 305,
        306, 307, 308, 309, 310, 311, 312, 313, 314, 340, 315, 316, 317, 318, 278, 319,
        281, 320, 321, 322, 323, 324, 287, 325, 326, 290, 327, 329, 330, 331, 333, 328,
        332, 334, 335, 336, 337, 341, 339, 342, 343, 344, 345, 346, 347, 348, 349, 350,
        351, 462, 352, 353, 354, 355, 356, 357, 358, 359, 360, 361, 362, 363, 364, 365,
        366, 367, 368, 369, 370, 371, 372, 373, 374, 375, 376, 377, 378, 379, 380, 381,
        382, 383, 384, 385, 386, 387, 388, 389, 390, 391, 392, 393, 394, 395, 396, 397,
        398, 399, 400, 401, 402, 403, 404, 405, 406, 407, 408, 409, 410, 411, 412, 413,
        414, 415, 416, 417, 418, 420, 422, 423, 424, 425, 426, 427, 428, 429, 430, 431,
        432, 433, 434, 435, 436, 437, 438, 439, 440, 441, 442, 443, 444, 445, 446, 447,
        448, 449, 450, 451, 452, 453, 454, 455, 456, 457, 458, 459, 460, 461, 343, 463,
        464, 465, 466, 467, 468, 469, 470, 471, 472, 473, 474, 475, 476, 477, 478, 479,
        480, 481, 482, 483, 484, 485, 486, 487, 488,
    ]
    from collections import Counter
    assert sorted(set(range(489))-set(order))==[182,186,203,205,338,419,421]
    assert Counter(order)-Counter(range(489))==Counter([172,193,278,281,287,290,343])
    return order

def normalize(words):
    """Schedule existing operations and assign their integer and FP registers."""
    assert len(words)==489
    w=[words[i]for i in ribbon_order()]
    assert w[183]==w[206]==0
    # One word separates each of the length, amplitude and progress locals.
    for i in (145,216,227,243,245,258,261,345,458,470):
        assert w[i]>>21&31==29 and (w[i]&65535) in (208,212,216)
        w[i]-=4
    # The normalization join and the loop entry move within the same slot.
    assert w[195]&65535==16 and w[469]&65535==65327
    w[195]-=1;w[469]-=2
    roles=[
        (11, 18, 20, [2, 8]),
        (16, 18, 20, [3, 36]),
        (11, 9, 24, [3, 58, 59, 60]),
        (11, 20, 17, [6]),
        (11, 17, 18, [7]),
        (21, 9, 24, [8, 59, 61, 445]),
        (21, 17, 18, [22, 23, 34, 39]),
        (16, 10, 9, [24, 34]),
        (16, 15, 11, [25, 51, 57, 61]),
        (21, 20, 17, [26, 41, 53, 84]),
        (21, 15, 11, [27, 57]),
        (16, 24, 8, [29]),
        (16, 8, 25, [30, 31]),
        (21, 24, 8, [31]),
        (16, 11, 12, [32, 35, 75, 385]),
        (11, 12, 10, [37, 466]),
        (21, 11, 12, [38, 386]),
        (21, 12, 10, [42, 417]),
        (16, 25, 15, [55, 58, 59, 439, 440]),
        (16, 9, 24, [60, 442]),
        (16, 10, 25, [66, 69, 72]),
        (16, 24, 12, [67, 434]),
        (21, 10, 25, [68, 69]),
        (11, 10, 25, [68]),
        (11, 11, 9, [72]),
        (21, 24, 9, [75]),
        (21, 18, 20, [77]),
        (16, 12, 10, [87, 90, 411, 458]),
        (16, 8, 9, [117, 313, 341, 383]),
        (16, 15, 12, [118]),
        (11, 25, 8, [120]),
        (21, 25, 8, [121, 275, 303]),
        (21, 15, 9, [125]),
        (16, 8, 12, [125, 278, 306]),
        (11, 22, 2, [142]),
        (16, 8, 4, [143, 160, 161, 165, 166, 168, 172, 174, 277, 280]),
        (16, 10, 8, [144, 152, 154, 364, 373, 461, 466, 470]),
        (16, 22, 2, [146, 156, 164]),
        (11, 8, 4, [146, 178]),
        (6, 4, 6, [146, 164, 165, 169, 173, 187, 201, 280, 322]),
        (11, 20, 12, [147, 176, 181, 189]),
        (11, 4, 6, [152, 165, 168, 172, 177, 188, 202, 281, 323]),
        (6, 6, 10, [152, 156, 158, 175]),
        (16, 4, 6, [153, 155, 157, 158, 159, 162]),
        (11, 6, 10, [155, 158, 162, 164, 173, 221, 270, 279, 329]),
        (6, 26, 20, [155]),
        (11, 10, 8, [156, 169, 293, 315, 347, 355, 358, 367, 376, 380, 405, 413, 421]),
        (6, 28, 22, [162]),
        (16, 6, 10, [163, 177, 217, 236, 239, 244, 245, 265, 276, 326]),
        (6, 30, 24, [168]),
        (16, 30, 24, [169]),
        (16, 28, 10, [171]),
        (11, 6, 22, [171]),
        (6, 8, 4, [171]),
        (6, 24, 14, [172]),
        (16, 26, 20, [173]),
        (16, 30, 4, [175]),
        (11, 8, 24, [175]),
        (6, 12, 16, [177]),
        (16, 28, 22, [178]),
        (16, 26, 8, [180]),
        (11, 10, 20, [180]),
        (6, 4, 10, [180, 289, 310]),
        (6, 22, 20, [181]),
        (16, 24, 14, [182, 360, 362, 387]),
        (11, 24, 14, [182, 203]),
        (6, 10, 4, [182]),
        (16, 12, 16, [184]),
        (11, 12, 16, [184]),
        (6, 6, 8, [184]),
        (16, 4, 10, [185]),
        (6, 8, 18, [185]),
        (16, 8, 18, [186]),
        (11, 8, 18, [186]),
        (6, 8, 10, [186, 203, 336, 348, 358, 367, 405, 413, 421]),
        (16, 6, 8, [187, 200, 201, 285]),
        (11, 10, 4, [187, 199, 201, 335]),
        (16, 8, 10, [188, 208, 355, 374, 393, 395]),
        (6, 16, 26, [188]),
        (16, 16, 26, [189]),
        (16, 20, 12, [193, 194, 196, 227, 258]),
        (11, 16, 26, [197]),
        (6, 16, 2, [202]),
        (16, 16, 2, [203, 205, 207]),
        (11, 10, 16, [205]),
        (6, 6, 4, [205, 290]),
        (11, 4, 18, [207]),
        (16, 6, 4, [209, 319]),
        (16, 10, 6, [213, 243, 269]),
        (11, 12, 14, [215]),
        (11, 10, 6, [218, 239, 273]),
        (16, 12, 14, [219, 234]),
        (6, 10, 6, [234, 241, 264, 272]),
        (16, 12, 15, [250, 253, 296, 315, 317, 391]),
        (11, 22, 20, [260, 342]),
        (16, 25, 8, [267, 302]),
        (16, 14, 11, [273, 275, 300, 323, 325, 365]),
        (6, 14, 8, [279]),
        (11, 14, 8, [280]),
        (16, 15, 9, [282, 284]),
        (21, 8, 12, [284, 307]),
        (16, 8, 6, [286, 289, 308]),
        (11, 6, 8, [288]),
        (6, 16, 4, [288]),
        (11, 16, 4, [289]),
        (11, 4, 10, [291, 314]),
        (6, 10, 8, [291, 314, 356, 379, 402, 412, 420, 466]),
        (16, 3, 2, [292, 307, 334]),
        (11, 6, 4, [292, 321]),
        (16, 24, 13, [293, 295, 311, 312]),
        (21, 12, 15, [297, 392]),
        (16, 13, 24, [298, 370, 372]),
        (21, 13, 24, [299]),
        (21, 14, 11, [301, 372]),
        (16, 9, 25, [304, 337, 339, 380, 382]),
        (21, 9, 25, [305]),
        (16, 11, 14, [309]),
        (11, 8, 6, [310]),
        (21, 11, 14, [311]),
        (21, 15, 13, [313, 382]),
        (21, 24, 13, [317, 325, 328, 330, 331, 332, 333, 334, 339]),
        (6, 14, 10, [320]),
        (16, 14, 10, [321, 438]),
        (16, 10, 4, [327]),
        (6, 16, 8, [329]),
        (16, 16, 8, [335]),
        (11, 8, 10, [337, 359, 368, 377, 406, 414, 422]),
        (16, 15, 13, [375]),
        (21, 8, 9, [384]),
        (21, 24, 14, [388]),
        (16, 25, 11, [394, 419]),
        (16, 14, 5, [397, 399]),
        (21, 25, 11, [399, 425]),
        (16, 9, 8, [401, 426]),
        (21, 9, 8, [403, 427]),
        (16, 15, 25, [403, 404, 432]),
        (16, 11, 9, [407, 409, 430]),
        (21, 15, 25, [409, 433]),
        (16, 10, 14, [415, 417]),
        (16, 14, 24, [423, 425]),
        (16, 8, 13, [428]),
        (21, 8, 13, [429]),
        (21, 11, 9, [431]),
        (21, 24, 12, [435]),
        (16, 13, 14, [436]),
        (21, 13, 14, [437]),
        (16, 12, 5, [437]),
        (21, 14, 10, [439]),
        (16, 8, 11, [445, 446]),
        (16, 20, 16, [454, 465]),
        (16, 16, 14, [455, 467]),
        (16, 14, 12, [456, 468]),
        (11, 20, 16, [457]),
        (6, 20, 16, [457]),
        (11, 16, 14, [460]),
        (6, 16, 14, [460]),
        (6, 12, 20, [462]),
        (11, 14, 12, [463]),
        (6, 14, 12, [463]),
    ]

    for shift,old,new,uses in roles:
        for i in uses:
            assert w[i]>>shift&31==old,(i,shift,old)
            w[i]^=(old^new)<<shift
    return w

def guard_rows(data,refs):
    assert hashlib.sha256(data).hexdigest()=='104bcdb6da7543656a77620c90a7e7951964680111590c9c72cd29365768b7f0'
    raw=struct.unpack('>489I',data)
    fixed,rel=resolved(data,refs);order=ribbon_order()
    norm=normalize(struct.unpack('>489I',fixed));out=[]
    def ref(rs,i):
        rows=rs.get(4*i,[])
        assert len(rows)<=1
        return ':'.join(rows[0]) if rows else '-'
    for i,j in enumerate(order):
        word,after=raw[i],norm[i]
        a,b=ref(refs,i),ref(rel,j)
        if word==after and a==b:continue
        if '.rodata' in a or 'D_800AB0' in b:note='Bind the ribbon float to its original literal slot'
        elif a!='-' or b!='-':note='Preserve ribbon setup and sine call bindings during scheduling'
        elif i in (195,469):note='Retarget the ribbon normalization join or loop entry'
        elif i in (318,320,326,329):note='Recompute the second corner Y and Z offsets from the saved edge'
        elif i in (183,206):note='Restore independent multiply latency spacing'
        elif i==462:note='Carry the advanced ribbon phase to the next segment'
        elif i in (145,216,227,243,245,258,261,345,458,470):note='Align private length amplitude and progress stack slots'
        elif i!=j:note='Schedule independent ribbon geometry and cursor operations'
        else:note='Align ribbon integer and floating register assignments'
        out.append(f'{OWNER},{FN},0x{i*4:03X},0x{word:08X},0x{after:08X},{a},{b},{note},,,false')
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
    assert len(trefs)==len(refs)==38 and len(data)==1956 and len(truth)==1956
    actual=ribbon_words(data,refs);original_words=bound_blob(truth,trefs,SYMBOLS)
    assert struct.pack('>489I',*original_words)==(O/'original-target.bin').read_bytes()
    assert sum(a!=b for a,b in zip(actual,original_words))==359 and normalize(actual)==list(original_words)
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
    assert fs[FN]['size']==1956 and fs[FN]['value']+1956==fs['func_151D08F0']['value'],(fs[FN],len(out))
    old=list(csv.DictReader(BEFORE_GUARDS.read_text().splitlines()));assert not any(r['function']==FN for r in old)
    extra=guard_rows(data,refs)
    assert GUARDS.read_bytes()==BEFORE_GUARDS.read_bytes()+extra
    # Each stale expected value must stop the padder before assembly.
    lines=extra.decode().splitlines()
    test=O/'stale-v31.csv';assert not test.exists()
    receipts=[]
    rows=BEFORE_GUARDS.read_bytes().splitlines(keepends=True)
    owner_prefix=rows[0]+b''.join(x for x in rows[1:]if x.startswith(OWNER.encode()+b','))
    assert len(owner_prefix.splitlines())==1238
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
    assert len({r['probe_SHA256']for r in receipts})==361
    (O/'stale-receipts-v31.json').write_text(json.dumps(receipts,indent=2)+'\n')
    for i in (1,2):assert not (O/f'selected-v31-stage{i}.log').read_bytes()
    def warnings(name):
        s=(O/(name+'-stage0.log')).read_text()
        import re
        assert s.count('cfe:')==s.count('Warning 712:')==6
        return re.sub(r'Warning 712: [^\n]*?, line \d+:','Warning 712:',s)
    assert warnings('baseline-v4')==warnings('selected-v31')
    row=dict(passed=True,original_substitution_whole_object_equal=True,both_padders_checked=True,owner_functions=52,unchanged_neighbors=51,prior_owner_guards=sum(r['filename']==OWNER for r in old),new_guards=361,direct=130,unaligned_direct=130,literal_bindings=7,word_replacements=361,insertions=0,stale_controls=len(lines),normalized_words=489,frame=328,alignment_words=0,exact_original_binding_count=len(trefs),raw_and_padded_equal=False,preexisting_pointer_warnings=6,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(row,flush=True)
if __name__=='__main__':main()
