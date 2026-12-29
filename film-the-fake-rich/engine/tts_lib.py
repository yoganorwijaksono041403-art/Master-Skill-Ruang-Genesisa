import sherpa_onnx,numpy as np,soundfile as sf,glob,os
D=glob.glob(os.path.dirname(os.path.abspath(__file__))+'/sherpa*supertonic*/')[0]
def make(th=1):
    m=sherpa_onnx.OfflineTtsSupertonicModelConfig(duration_predictor=D+'duration_predictor.int8.onnx',text_encoder=D+'text_encoder.int8.onnx',vector_estimator=D+'vector_estimator.int8.onnx',vocoder=D+'vocoder.int8.onnx',tts_json=D+'tts.json',unicode_indexer=D+'unicode_indexer.bin',voice_style=D+'voice.bin')
    c=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(supertonic=m,num_threads=th))
    return sherpa_onnx.OfflineTts(c)
def say(t,text,sid,speed=1.0,steps=16,seed=None):
    g=sherpa_onnx.GenerationConfig();g.sid=sid;g.speed=speed;g.num_steps=steps;g.extra={'lang':'id'}
    if seed is not None:g.extra={'lang':'id','seed':str(seed)}
    a=t.generate(text,g);return np.array(a.samples,dtype=np.float32),a.sample_rate
