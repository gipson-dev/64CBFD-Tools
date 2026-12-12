"""Require the static proof to reject independent data, control, operator and binding errors."""
from tools.tests.game_visibility_collector_1518652c_match_allocation import *
def main():
    dest=O/'proof-controls-v27.json';assert not dest.exists();rows,refs,_=build();stage=tuple(r['word']for r in rows);retail,origrefs=reference();assert json.loads((O/'allocation-proof-v26.json').read_bytes())['passed']
    controls=[]
    mode=next(i for i,w in enumerate(stage)if w>>26==4 and w>>21&31==10 and w>>16&31==0)
    output=next(i for i,w in enumerate(stage)if w==R(16,0,4,37)and i>100)
    bitstore=next(i for i,w in enumerate(stage)if w>>26==43 and w>>21&31 not in(1,29)and 40<i<100)
    for name,index,word in [('mode-predicate',mode,(stage[mode]&~(31<<21))|(11<<21)),('output-object-argument',output,R(17,0,4,37)),('bit-store-value',bitstore,(stage[bitstore]&~(31<<16))|(8<<16)),('operator',output,stage[output]^2)]:
        changed=list(stage);changed[index]=word
        try:prove(tuple(changed),retail,refs,origrefs)
        except AssertionError as e:controls.append(dict(name=name,word=index,rejected=True,reason=str(e)))
        else:raise AssertionError(('Ineffective control',name))
    bad={k:list(v)for k,v in refs.items()};where=next(k for k,v in bad.items()if v==[('R_MIPS_HI16','D_800D3668')]);bad[where]=[('R_MIPS_HI16','D_800DBE3C')]
    try:prove(stage,retail,bad,origrefs)
    except AssertionError as e:controls.append(dict(name='data-binding',word=where//4,rejected=True,reason=str(e)))
    else:raise AssertionError('Ineffective binding control')
    result=dict(passed=True,effective_static_negative_controls=controls,source_installed=False,matching_credit=0);dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
