"""Ordinary compiled semantic negatives; no shape-only rejections count."""
from tools.experiments.game_cash_label_constructor_151d6bfc_match import *
import tools.tests.game_cash_label_constructor_151d6bfc_match_guest as g

def defined_contract(m,c):
    obs=m.observations
    if len(obs)!=2+bool(c.text):return False
    t,a,blob=obs[0]
    if t!=g.MODEL or a[1:]!=(0,0x3f800000,0,0,0,c.channel&255,g.U(c.owner)):return False
    if any(int.from_bytes(blob[p:p+n],'big')!=v for p,n,v in g.MODEL_FIELDS):return False
    if blob[64]!=m.initial[g.ACTOR+59] or blob[68:80]!=g.data(m.initial,SYMBOLS['D_800A5480'],12):return False
    t,a,blob=obs[1]
    if t!=g.TEXT or (a[0],*a[2:])!=(99,150,16,3,1,c.channel&255,g.U(c.owner)):return False
    word=0x36390000 if c.mutation&1 else g.read(m.initial,SYMBOLS['D_800AB250'])
    if blob!=word.to_bytes(4,'big'):return False
    roots=[t for t,a in m.calls if t in (g.MODEL,g.GET,g.LOOKUP,g.TEXT)]
    if roots!=[g.MODEL,g.GET,g.LOOKUP,g.TEXT]:return False
    if c.text:
        t,a,blob=obs[2]
        if t!=g.COPY or a[0]!=g.TEXT_NODE+80 or a[2]!=16:return False
        if int.from_bytes(blob[:4],'big')!=g.ACTOR or blob[4]!=m.initial[g.ACTOR+59]^(0x55 if c.mutation&1 else 0):return False
        if int.from_bytes(blob[8:12],'big')!=g.amount(c)or blob[12:]!=bytes.fromhex('0008001f'):return False
    return True

def main():
    dest=O/'semantic-controls-v22.json';assert not dest.exists();text=(O/'candidate-v18.c').read_text()
    start=text.index('void '+FN+'(');end=text.index('typedef struct {\n    u8 retained00[0x14];',start)
    head,body,tail=text[:start],text[start:end],text[end:]
    early=body.replace('    text.payload.amount = (u32)func_150859AC(0, 6);\n','')
    early=early.replace('    func_15157010((s32)&model,','    text.payload.amount = (u32)func_150859AC(0, 6);\n    func_15157010((s32)&model,')
    variants=dict(callback=body.replace('model.afterDraw = -1','model.afterDraw = -2'),
                  identity=body.replace('text.payload.identity = actor[0x3B]','text.payload.identity = actor[0x3C]'),
                  increment=body.replace('event + 0x64) + 1U','event + 0x64) + 2U'),
                  unsigned_state=body.replace('state < 3','(u32)state < 3U'),
                  unsigned_division=body.replace('(u32)((s32)(text.payload.amount * (u32)state) / 3)','(text.payload.amount * (u32)state) / 3U'),
                  bonus=body.replace('text.payload.amount += 100U','text.payload.amount += 99U'),
                  text_tag=body.replace('func_150CFF10(99,','func_150CFF10(98,'),
                  short_payload=body.replace('&text.payload, 16);','&text.payload, 15);'),
                  early_getter=early)
    assert len(variants)==9 and all(v!=body for v in variants.values())
    cases=[g.Case(),g.Case(mutation=7),g.Case(state=-2,value=0x80000000),g.Case(state=0,value=0x80000000),g.Case(state=1,value=0x7fffffff)]
    results=[]
    for label,changed in variants.items():
        source=O/('control-v22-'+label+'.c');assert not source.exists();source.write_text(head+changed+tail)
        raw=evaluate(source,'control-v22-'+label)
        assert same_functions(O/'candidate-v18-owner.o',raw,(FN,))==6 and normalized_pools(raw)==normalized_pools(O/'candidate-v18-owner.o')
        words=tuple(bound_blob(*payload(raw,FN),SYMBOLS));witness=None
        for i,c in enumerate(cases):
            m=g.Machine(words,c).run()
            if not defined_contract(m,c):witness=i;break
        assert witness is not None,('Ineffective semantic control',label)
        results.append(dict(label=label,witness=witness,ordinary_semantic_C=True,source_SHA256=sha(source)))
        print(json.dumps(dict(effective=label,witness=witness)),flush=True)
    result=dict(passed=True,effective_compiled_semantic_negatives=len(results),controls=results,
                no_instruction_patching_or_shape_only_rejection=True,all6_neighbors_and_pools_fixed=True,
                source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
