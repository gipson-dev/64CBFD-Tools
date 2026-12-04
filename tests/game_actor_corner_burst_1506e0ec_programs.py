"""Source-derived role/schedule projection, separately compared with retail.

This uses only the checked raw C stream, its five pointer roles, local addresses
and its explicit pair of finite -extent expressions. No retail word constructs
the projected stream. Two redundant materializations are omitted; one compiler-
merged finite negation is repeated for the separately written Z assignment.
"""
import json,struct
from tools.experiments import game_actor_corner_burst_1506e0ec_match as p
from tools.tests.game_actor_corner_burst_1506e0ec_proof import raw_words
LABEL='selected'
ENTRY=p.ENTRY
MATRIX,BURST,PARTICLES=0x150a7960,0x151875e0,0x151700d8
SYMBOLS=dict(D_800D154C=0x800d154c,D_80099D98=0x80099d98,D_80099D9C=0x80099d9c,func_150A7960=MATRIX,func_151875E0=BURST,func_151700D8=PARTICLES)
GP={23:30,30:20,20:22,22:21,21:23}
PREFIX=[0,3,2,5,6,1,7,8,9,10,11,12,13,14,15,16,17,18,19,21,20,22,24,26,25,23,27,28,29,31,37,38,32,30,33,4,34,35,36,39]
POST=[53,49,50,56,52,51,54,61,59,60,57,58,62,63,55]
ORDER=PREFIX+list(range(40,49))+POST+list(range(65,74))+[('repeat-neg',73)]+list(range(74,85))+list(range(86,121))
assert len(ORDER)==120
field=lambda w,shift,n:(w&~(31<<shift))|(n<<shift)
def mapping(i):
    assert i not in(64,85),'No explicit control edge may enter an omitted word'
    return ORDER.index(i)
def roles(w,i):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    imm=((w&65535)^32768)-32768
    if op==0:
        if fn in(33,35,37):
            for shift,r in((21,rs),(16,rt),(11,rd)):w=field(w,shift,GP.get(r,r))
    elif op in(4,5,20,21):
        w=field(field(w,21,GP.get(rs,rs)),16,GP.get(rt,rt))
    elif op==9:w=field(field(w,21,GP.get(rs,rs)),16,GP.get(rt,rt))
    elif op==15:w=field(w,16,GP.get(rt,rt))
    elif op in(35,43):
        w=field(w,21,GP.get(rs,rs))
        saved=rs==29 and 0x58<=imm<=0x7c
        if not saved:w=field(w,16,GP.get(rt,rt))
    elif op in(49,53,57,61):w=field(w,21,GP.get(rs,rs))
    fm={}
    if 49<=i<=64:fm={4:12,6:0}
    elif i in(67,70):fm={8:12}
    elif i in(73,74):fm={0:12}
    elif i in(79,81):fm={10:0}
    elif 89<=i<=103:fm={24:2,16:4}
    op=w>>26
    if op in(49,57):w=field(w,16,fm.get(w>>16&31,w>>16&31))
    elif op==17:
        fmt=w>>21&31
        if fmt in(0,4):w=field(w,11,fm.get(w>>11&31,w>>11&31))
        elif fmt==16:
            w=field(field(w,11,fm.get(w>>11&31,w>>11&31)),6,fm.get(w>>6&31,w>>6&31))
    return w
def normalize(words):
    assert len(words)==121 and words[0]==0x27bdff20
    assert words[4]==0x27be0094 and words[20]==0x03c08025 and words[100]==0x03c02025
    assert words[64]==0xc7ac00dc and words[73]==0x4600a007
    assert words[85]>>26==15 and words[86]>>26==35 and words[86]>>21&31==2
    result=[]
    for new,item in enumerate(ORDER):
        if isinstance(item,tuple):
            assert item==('repeat-neg',73);result.append(words[73]);continue
        i=item;w=roles(words[i],i)
        if i==20:w=0x27b00094
        elif i==100:w=0x27a40094
        elif i==61:
            assert words[i]==0x8fa600d4;w=0x44060000
        elif i==86:w=0x8fc20000
        op,rs=w>>26,w>>21&31
        if op in(1,4,5,6,7,20,21,22,23)or op==17 and rs==8:
            target=i+1+(((words[i]&65535)^32768)-32768);w=(w&~65535)|((mapping(target)-new-1)&65535)
        result.append(w)
    return result
def streams():
    original=list(struct.unpack('>120I',(p.O/'original-target.bin').read_bytes()));raw=raw_words(LABEL);normalized=normalize(raw)
    assert normalized==original,[(i,hex(a),hex(b))for i,(a,b)in enumerate(zip(normalized,original))if a!=b]
    return original,raw,normalized
def main():
    original,raw,norm=streams()
    from tools.tests.game_actor_corner_burst_1506e0ec_proof import prove
    paths=prove(original,raw);assert prove(original,norm)
    record=dict(function=p.FN,raw_words=121,retail_words=120,frame=224,quad_offset=148,output_offsets=[220,216,212],closed_GP_roles=GP,omitted_words=[64,85],repeated_source_finite_negation_after_word=73,reused_Z_load_word=61,cached_global_reload_word=86,all120_source_projected_words_equal_retail=True,source_independent_symbolic_proof=paths,raw_interrupted_prefix_or_identical_NEG_count_not_claimed=True,source_installed=False,matching_credit=0)
    (p.O/'projection-screen.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record),flush=True)
if __name__=='__main__':main()
