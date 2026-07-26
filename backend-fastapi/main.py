
# app.py
import os
import re
import tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import soundfile as sf
import streamlit as st
from kokoro import KPipeline

st.set_page_config(page_title="Hindi Audiobook Generator", page_icon="🎧", layout="wide")

VOICE="hm_psi"
SR=24000
MAX_CHARS=280

@st.cache_resource
def load_pipeline():
    return KPipeline(lang_code="h")

pipeline = load_pipeline()

def clean_text(text:str)->str:
    text=text.replace("\r","\n")
    text=re.sub(r"\n+","\n",text)
    text=re.sub(r"[ \t]+"," ",text)
    text=re.sub(r"[.]{2,}",".",text)
    text=re.sub(r"[!]{2,}","!",text)
    text=re.sub(r"[?]{2,}","?",text)
    return text.strip()

def split_text(text,max_chars=MAX_CHARS):
    text=text.replace("\n"," ")
    sents=[s.strip() for s in re.split(r'(?<=[।.!?])\s+',text) if s.strip()]
    chunks=[]
    cur=""
    for s in sents:
        if len(cur)+len(s)+1<=max_chars:
            cur=(cur+" "+s).strip()
        else:
            if cur:
                chunks.append(cur)
            while len(s)>max_chars:
                cut=s[:max_chars]
                p=cut.rfind(" ")
                if p<50: p=max_chars
                chunks.append(s[:p].strip())
                s=s[p:].strip()
            cur=s
    if cur:
        chunks.append(cur)
    return chunks

def synth(chunk,speed):
    audio=[]
    gen=pipeline(chunk,voice=VOICE,speed=speed)
    for _,_,a in gen:
        audio.append(a)
    if not audio:
        return np.array([],dtype=np.float32)
    return np.concatenate(audio)

st.title("🎧 Hindi Audiobook Generator (Kokoro)")
speed=st.slider("Speed",0.5,2.0,1.0,0.1)

uploaded=st.file_uploader("TXT file",type=["txt"])
default="नमस्ते। यह एक उदाहरण है।"
if uploaded:
    text=uploaded.read().decode("utf-8","ignore")
else:
    text=st.text_area("Paste Hindi text",default,height=300)

if st.button("Generate"):
    text=clean_text(text)
    if not text:
        st.error("Enter text.")
        st.stop()
    chunks=split_text(text)
    st.write(f"Chunks: {len(chunks)}")
    prog=st.progress(0.0)
    audios=[]
    # Sequential is safest for Kokoro. Enable small pool if desired.
    PARALLEL=False
    if PARALLEL:
        with ThreadPoolExecutor(max_workers=2) as ex:
            futs=[ex.submit(synth,c,speed) for c in chunks]
            for i,f in enumerate(futs):
                audios.append(f.result())
                prog.progress((i+1)/len(chunks))
    else:
        for i,c in enumerate(chunks):
            audios.append(synth(c,speed))
            prog.progress((i+1)/len(chunks))
    final=np.concatenate([a for a in audios if len(a)])
    out=os.path.join(tempfile.gettempdir(),"hindi_audiobook.wav")
    sf.write(out,final,SR)
    st.success("Done")
    st.audio(out)
    with open(out,"rb") as f:
        st.download_button("Download WAV",f,"hindi_audiobook.wav","audio/wav")
    st.info("Tip: For books longer than ~30 minutes, this chunking approach keeps generating until all chunks are complete.")
