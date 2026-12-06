"""Give the matrix-emission constructor and producer one semantically named payload type."""
from tools.experiments.game_owner_matrix_emitter_15109fb8_match import *

def recover_shared(body):
    text=(B/SRC).read_text();a,b=function_span(text,FN)
    text=text[:a]+body+text[b:]
    old='''typedef struct {
    u8 *owner;
    f32 zero;
    f32 value;
    s8 first, second;
} OwnerValuePayload1368C0;'''
    new='''typedef struct {
    u8 *owner;
    f32 phase;
    f32 rate;
    s8 updateCallback, emitCallback;
} OwnerMatrixEmissionState1368C0;'''
    assert text.count(old)==1
    text=text.replace(old,new)
    a,b=function_span(text,'func_15109ED4');old_ctor=text[a:b]
    constructor=old_ctor.replace('OwnerValuePayload1368C0','OwnerMatrixEmissionState1368C0')
    for name,replacement in (('first','updateCallback'),('second','emitCallback'),('value','rate')):
        constructor=re.sub(r'\b'+name+r'\b',replacement,constructor)
    constructor=constructor.replace('payload.zero','payload.phase')
    text=text[:a]+constructor+text[b:]
    text=text.replace('/* Create an owner payload with the requested value and signed settings. */',
                      '/* Create a matrix-emission payload with its rate and signed callbacks. */')
    return text
