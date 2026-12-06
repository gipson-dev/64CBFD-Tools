"""One named 20-byte payload for the constructor and two-segment producer."""
from tools.experiments.game_two_segment_particle_emitter_1510a40c_match import *

def recover_shared(body):
    text=(B/SRC).read_text();a,b=function_span(text,FN);text=text[:a]+body+text[b:]
    old='    f32 value0;\n    f32 value1;\n    f32 value2;\n} OwnerFloatPayload;'
    new='    f32 phase;\n    f32 baseRate;\n    f32 rateRange;\n} OwnerFloatPayload;'
    assert text.count(old)==1;text=text.replace(old,new)
    assert text.count('OwnerFloatPayload')in(2,4);text=text.replace('OwnerFloatPayload','OwnerParticleEmissionState1368C0')
    a,b=function_span(text,'func_1510A344');ctor=text[a:b]
    for old,new in(('payload.value0','payload.phase'),('payload.value1','payload.baseRate'),('payload.value2','payload.rateRange')):
        assert ctor.count(old)==1;ctor=ctor.replace(old,new)
    ctor=re.sub(r'\barg3\b','category',ctor);text=text[:a]+ctor+text[b:]
    a,b=function_span(text,FN);target=text[a:b]
    for old,new in(('state->value0','state->phase'),('state->value1','state->baseRate'),('state->value2','state->rateRange')):target=target.replace(old,new)
    text=text[:a]+target+text[b:]
    text=text.replace('/* Create an owner-linked payload with three initial float values. */','/* Create a random-rate particle emitter with the owner\'s captured identity. */')
    return text
