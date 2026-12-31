#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""📚 কন্টেন্ট সিরিজ স্টুডিও — পাঠ্য'র বারান্দা
১০টি সিগনেচার বাংলা কন্টেন্ট সিরিজ — প্রতিটার নিজস্ব কণ্ঠে প্রিমিয়াম পোস্ট,
সাপ্তাহিক কন্টেন্ট প্ল্যান, ক্যাপশন+হ্যাশট্যাগ। (ব্র্যান্ড-গড়া কন্টেন্টের ব্রেইন)"""
import os, re, json, time
import requests
import streamlit as st

# নিজের key (session) > Space secret/env — পরে পেইড key যোগ করা যায়
def _uk(name, default=""):
    try:
        v = (st.session_state.get("user_keys") or {}).get(name, "")
        if v: return v.strip()
    except Exception: pass
    return os.environ.get(name, default).strip()

# ════════════ LLM — মাল্টি-ইঞ্জিন (token-হেডরুম ফিক্সসহ) ════════════
def _oai(base, key, model, system, prompt, temp, mt):
    r = requests.post(base + "/chat/completions",
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        json={"model": model, "messages": ([{"role": "system", "content": system}] if system else [])
              + [{"role": "user", "content": prompt}], "temperature": temp, "max_tokens": mt}, timeout=180)
    if r.status_code == 200: return r.json()["choices"][0]["message"]["content"]
    raise RuntimeError(f"{r.status_code} {r.text[:80]}")
OR_MODELS = ["openai/gpt-oss-120b:free", "openai/gpt-oss-20b:free",
             "qwen/qwen3-next-80b-a3b-instruct:free", "meta-llama/llama-3.3-70b-instruct:free"]
def _eng_mistral(sys, p, t, mt):
    k = _uk("MISTRAL_API_KEY")
    if not k: raise RuntimeError("no mistral")
    return _oai("https://api.mistral.ai/v1", k, _uk("MISTRAL_MODEL") or "mistral-large-latest", sys, p, t, mt), "Mistral"
def _eng_openrouter(sys, p, t, mt):
    keys = [_uk(k) for k in ("OPENROUTER_API_KEY", "OPENROUTER_API_KEY1", "OPENROUTER_API_KEY2")]
    keys = [k for k in keys if k]
    if not keys: raise RuntimeError("no openrouter")
    want = _uk("OPENROUTER_MODEL") or OR_MODELS[0]
    last = "or fail"
    for m in [want] + [x for x in OR_MODELS if x != want]:
        for key in keys:
            try: return _oai("https://openrouter.ai/api/v1", key, m, sys, p, t, mt), "OpenRouter·" + m.split("/")[-1]
            except Exception as e: last = str(e)[:80]
    raise RuntimeError(last)
def _eng_gemini(sys, p, t, mt):
    for k in ["GEMINI_API_KEY", "GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3", "GEMINI_API_KEY_4", "GEMINI_API_KEY_5"]:
        key = _uk(k)
        if not key: continue
        try:
            import google.genai as genai
            cl = genai.Client(api_key=key)
            cfg = {"temperature": t, "max_output_tokens": mt + 3000}  # thinking-হেডরুম
            if sys: cfg["system_instruction"] = sys
            r = cl.models.generate_content(model=_uk("GEMINI_MODEL") or "gemini-2.5-flash",
                contents=p, config=genai.types.GenerateContentConfig(**cfg))
            if r.text: return r.text, "Gemini"
        except Exception as e:
            if any(x in str(e) for x in ["429", "quota", "RESOURCE", "INVALID", "SUSPEND", "PERMISSION", "403"]): continue
            continue
    raise RuntimeError("gemini fail")
def _eng_groq(sys, p, t, mt):
    k = _uk("GROQ_API_KEY")
    if not k: raise RuntimeError("no groq")
    return _oai("https://api.groq.com/openai/v1", k, _uk("GROQ_MODEL") or "llama-3.3-70b-versatile", sys, p, t, min(mt, 7000)), "Groq"
ENGINE_FN = {"⭐ Mistral": _eng_mistral, "🌐 OpenRouter": _eng_openrouter, "✨ Gemini": _eng_gemini, "⚡ Groq": _eng_groq}
ENGINES = list(ENGINE_FN.keys()) + ["🔄 অটো"]
_AUTO = [_eng_mistral, _eng_openrouter, _eng_gemini, _eng_groq]
def llm(prompt, system=None, temp=0.9, engine="🔄 অটো", mt=1400):
    order = [ENGINE_FN[engine]] + [f for f in _AUTO if f is not ENGINE_FN.get(engine)] if engine in ENGINE_FN else _AUTO
    for fn in order:
        try:
            txt, name = fn(system, prompt, temp, mt)
            if txt and txt.strip(): return txt.strip(), name
        except Exception: continue
    return "", "—"

# ════════════ ১০টি সিগনেচার সিরিজ ════════════
SERIES = {
 "🌑 মনোকথা": dict(en="Inner Monologue", voice="গভীর, আত্মমগ্ন, প্রথম-পুরুষ; কাঁচা সৎ অনুভূতি, রাতের নৈঃশব্দ্য",
    freq="৩ দিনে ১ বার", time="রাত ২–৪টা", engage="খুব গভীর আবেগ",
    topics=["একাকীত্ব", "নিজের সাথে কথা", "ভয়", "অপ্রকাশিত কষ্ট"]),
 "🏙️ প্রশ্নের শহর": dict(en="Questions", voice="উসকে-দেওয়া প্রশ্ন, সমাজকে আয়না; বিতর্ক-উদ্দীপক কিন্তু ভদ্র",
    freq="সপ্তাহে ২ বার", time="শুক্র ও রবি সন্ধ্যা", engage="তীব্র আলোচনা",
    topics=["আমরা কেন চুপ থাকি?", "সফলতা মানে কী?", "ভদ্রতা না কপটতা?"]),
 "🧬 বাঙালির ডিএনএ": dict(en="Culture", voice="নস্টালজিক, গর্বিত, সাংস্কৃতিক স্মৃতি ও ঐতিহ্য",
    freq="সপ্তাহে ১ বার", time="বুধবার দুপুর", engage="স্মৃতি+গর্ব",
    topics=["পুরোনো ঈদ", "নকশি কাঁথা", "মায়ের রান্না", "গ্রামের উঠোন"]),
 "🤖 যন্ত্র ও মানবিকতা": dict(en="Tech Philosophy", voice="চিন্তাশীল কর্তৃত্ব; প্রযুক্তি ও মানুষের সম্পর্ক",
    freq="সপ্তাহে ১ বার", time="শুক্রবার বিকেল", engage="কর্তৃত্ব গড়া",
    topics=["AI কি অনুভব করে?", "স্ক্রিনের আড়ালে একাকীত্ব", "তথ্যের যুগে নীরবতা"]),
 "🌆 শহর পরিবর্তনী": dict(en="Local Stories", voice="রিলেটেবল রিপোর্তাজ; স্থানীয় থেকে জাতীয় গল্প",
    freq="সপ্তাহে ২ বার", time="সোম ও বৃহস্পতি সন্ধ্যা", engage="রিলেটেবল",
    topics=["রিকশাচালকের গল্প", "ফুটপাতের চা", "বদলে যাওয়া পাড়া"]),
 "💗 হৃদয়ের খোঁজ": dict(en="Personal", voice="আবেগী স্মৃতিকথা; ব্যক্তিগত সত্য অভিজ্ঞতা",
    freq="১৫ দিনে ১ বার", time="নমনীয় (সংবেদনশীল)", engage="খুব গভীর আবেগ",
    topics=["প্রথম বিচ্ছেদ", "বাবার নীরব ভালোবাসা", "হারানো বন্ধু"]),
 "🌿 ভাষার বাগান": dict(en="Words", voice="শব্দের গভীরতা ও সৌন্দর্য; ব্যুৎপত্তি, অর্থের স্তর",
    freq="সপ্তাহে ২ বার", time="ধারাবাহিক", engage="ভাষাপ্রেমী+শিক্ষার্থী",
    topics=["'মায়া' শব্দের অর্থ", "অভিমান বনাম রাগ", "নিঃসঙ্গতা ও একাকীত্ব"]),
 "🌌 রাতের সাক্ষী": dict(en="Night Thoughts", voice="বিষণ্ণ, ঘনিষ্ঠ; রাত ২টার নিঃশব্দ ভাবনা",
    freq="সপ্তাহে ২ বার", time="রাত ২–৩টা", engage="কাল্ট অনুসারী",
    topics=["ঘুম আসে না কেন", "শহর ঘুমালে", "পুরোনো মেসেজ"]),
 "🌍 সীমানার বাইরে": dict(en="Geopolitics", voice="বিশ্লেষণী, তথ্য-নির্ভর; ভূরাজনীতি সহজ ভাষায়",
    freq="সপ্তাহে ১ বার", time="শনিবার দুপুর", engage="কর্তৃত্ব",
    topics=["ছোট দেশের কূটনীতি", "নদীর পানির রাজনীতি", "অভিবাসনের গল্প"]),
 "⚖️ মানুষের হিসাব": dict(en="Economics + Humanity", voice="অর্থনীতি ও মানবিকতা মিশিয়ে; প্রভাব-কেন্দ্রিক",
    freq="সপ্তাহে ২ বার", time="সোম ও বৃহস্পতি সন্ধ্যা", engage="প্রভাবশালী",
    topics=["দ্রব্যমূল্য ও স্বপ্ন", "শ্রমের মর্যাদা", "ঋণের ফাঁদ"]),
}

SYS = ("তুমি বাংলা ভাষার একজন শীর্ষস্থানীয় কন্টেন্ট-লেখক, যিনি ব্র্যান্ড-গড়া ভাইরাল ফেসবুক পোস্ট লেখেন। "
       "ভাষা হবে মানুষের মতো — কাঁচা, আন্তরিক, AI-গন্ধহীন। বুলেট/শিরোনাম/**বোল্ড**/ইমোজি-স্প্যাম নয়; "
       "শুধু প্রবাহমান কথ্য বাংলা। প্রথম লাইনেই স্ক্রল থামানো হুক, মাঝে টান, শেষে ভাবানো প্রশ্ন।")

def write_post(series_key, topic, words, engine, premium=True):
    s = SERIES[series_key]
    prem = ("\n★★ প্রিমিয়াম: মনে মনে ২-৩টি ভিন্ন অ্যাঙ্গেল/হুক ভাবো, তারপর সবচেয়ে শক্তিশালী, মৌলিক ও "
            "আবেগী সংস্করণটিই লেখো। ক্লিশে ও দুর্বল লাইন বাদ।" if premium else "")
    p = (f"সিরিজ: {series_key} ({s['en']})\nএই সিরিজের কণ্ঠ/ঢঙ: {s['voice']}\n"
         f"বিষয়: {topic or 'এই সিরিজের উপযুক্ত একটি বিষয় নিজে বেছে নাও'}\n"
         f"এই সিরিজের নিজস্ব কণ্ঠে ~{words} শব্দের একটি ফেসবুক পোস্ট লেখো — হুক, প্রবাহ, শেষে প্রশ্ন। "
         f"শুধু পোস্টের লেখা।{prem}")
    txt, name = llm(p, SYS, temp=0.95, engine=engine, mt=max(700, words * 4 + 300))
    txt = re.sub(r'\*\*([^*]+)\*\*', r'\1', txt or "")
    return re.sub(r'^\s*[-•*#]\s*', '', txt, flags=re.M).strip(), name

def weekly_plan(engine):
    rows = []
    for k, s in SERIES.items():
        rows.append(f"{k} — {s['freq']} · {s['time']}")
    plan_ctx = "\n".join(rows)
    p = ("নিচের ১০টি সিরিজ ও তাদের রিদম দেখে একটি বাস্তব ৭-দিনের (সোম→রবি) কন্টেন্ট ক্যালেন্ডার দাও। "
         "প্রতিদিন: কোন সিরিজ, কোন সময়, আর ঐ দিনের জন্য একটি নির্দিষ্ট পোস্ট-আইডিয়া (১ লাইন)। "
         "গুছিয়ে, বাংলায়, প্রতিদিন আলাদা লাইনে।\n\nসিরিজ:\n" + plan_ctx)
    txt, name = llm(p, SYS, temp=0.9, engine=engine, mt=1500)
    return (txt or "").strip(), name

_TAGS = ["#বাংলা", "#গল্প", "#অনুভূতি", "#জীবন", "#bangla", "#bengali", "#thoughts", "#viralbangla"]
def caption(post, series_key):
    s = SERIES[series_key]
    first = (post or "").strip().splitlines()[0][:80] if post else ""
    cap = f"{series_key.split(' ',1)[-1]}\n\n{first}...\n\n"
    cap += "💭 পুরোটা পড়ুন ↑ · ফলো করুন 📖 পাঠ্য'র বারান্দা\n\n" + " ".join(_TAGS)
    return cap

# ════════════ UI ════════════
st.set_page_config(page_title="কন্টেন্ট সিরিজ স্টুডিও", page_icon="📚", layout="wide")
st.markdown("""<style>.stApp{background:#0f1115;color:#e8edf5}h1,h2,h3{color:#ffd479}
.stButton button{border-radius:10px}.card{background:#171a21;border:1px solid #2a2f3a;border-radius:12px;padding:.8rem 1rem}</style>""",
            unsafe_allow_html=True)
st.title("📚 কন্টেন্ট সিরিজ স্টুডিও")
st.caption("১০টি সিগনেচার সিরিজ — প্রতিটার নিজস্ব কণ্ঠে প্রিমিয়াম পোস্ট + সাপ্তাহিক প্ল্যান। ব্র্যান্ড গড়ার ব্রেইন।")
st.markdown("<div style='margin:.3rem 0'>"
 "<a href='https://nazmulmondol45-design-studio.hf.space/' target='_blank' style='color:#9fd'>🎨 ডিজাইন</a> · "
 "<a href='https://nazmulmondol45-fb-content-studio.hf.space/' target='_blank' style='color:#9fd'>✍️ কন্টেন্ট</a> · "
 "<a href='https://nazmulmondoldu-kobita-studio.hf.space/' target='_blank' style='color:#9fd'>📜 কবিতা</a>"
 "</div>", unsafe_allow_html=True)

# 🔑 নিজের key (পরে পেইড key যোগ করার জন্য)
st.session_state.setdefault("user_keys", {})
with st.sidebar:
    st.markdown("### 🔑 নিজের API Key")
    st.caption("পরে ভালো/পেইড key কিনলে এখানে বসাও — তখন লেখা আরও ভালো হবে। শুধু এই সেশনে থাকে।")
    _flds = {"GEMINI_API_KEY":"Gemini","OPENROUTER_API_KEY":"OpenRouter","MISTRAL_API_KEY":"Mistral",
             "GROQ_API_KEY":"Groq"}
    with st.form("kf"):
        _v = {k: st.text_input(l, value=st.session_state["user_keys"].get(k,""), type="password", key="uk_"+k) for k,l in _flds.items()}
        if st.form_submit_button("💾 সেভ", use_container_width=True):
            for k,val in _v.items():
                if val.strip(): st.session_state["user_keys"][k]=val.strip()
            st.success("✅ সেভ হলো")

c1, c2, c3 = st.columns([1.4, 1, 1])
series_key = c1.selectbox("📚 সিরিজ", list(SERIES.keys()))
engine = c2.selectbox("🧠 ইঞ্জিন", ENGINES, index=len(ENGINES)-1)
words = c3.select_slider("📏 শব্দ", [80, 120, 180, 250, 350], value=180)
S = SERIES[series_key]
st.markdown(f"<div class='card'><b>{series_key}</b> · <i>{S['en']}</i><br>"
            f"<small style='color:#9aa4b2'>🎙️ {S['voice']}<br>"
            f"🗓️ {S['freq']} · ⏰ {S['time']} · 🔥 {S['engage']}</small></div>", unsafe_allow_html=True)
topic = st.text_input("🎯 বিষয় (ঐচ্ছিক — ফাঁকা রাখলে AI বেছে নেবে)",
                      placeholder="যেমন: " + " · ".join(S["topics"][:3]))
premium = st.toggle("✨ প্রিমিয়াম মান (মাল্টি-পাস)", value=True)

st.session_state.setdefault("post", ""); st.session_state.setdefault("post_eng", "")
b1, b2 = st.columns([1.4, 1])
if b1.button("✨ পোস্ট লেখো (এই সিরিজের কণ্ঠে)", type="primary", use_container_width=True):
    with st.spinner("✍️ লিখছি..."):
        st.session_state["post"], st.session_state["post_eng"] = write_post(series_key, topic, words, engine, premium)
if b2.button("🔄 অন্যটা দাও", use_container_width=True):
    with st.spinner("🔄 নতুন..."):
        st.session_state["post"], st.session_state["post_eng"] = write_post(
            series_key, (topic + " (আগেরটা থেকে সম্পূর্ণ ভিন্ন অ্যাঙ্গেল)").strip(), words, engine, premium)

if st.session_state["post"]:
    st.markdown(f"#### 📝 পোস্ট  <small style='color:#888'>· {st.session_state['post_eng']}</small>", unsafe_allow_html=True)
    st.markdown(f"<div class='card' style='white-space:pre-wrap;line-height:1.8'>{st.session_state['post']}</div>", unsafe_allow_html=True)
    with st.expander("📋 পোস্ট কপি করুন"):
        st.code(st.session_state["post"], language=None)
    with st.expander("📋 ফেসবুক ক্যাপশন + হ্যাশট্যাগ"):
        st.code(caption(st.session_state["post"], series_key), language=None)
    st.download_button("⬇️ পোস্ট ডাউনলোড", st.session_state["post"].encode("utf-8"),
                       file_name="post.txt", use_container_width=True)
    st.caption("👉 ভিজ্যুয়াল বানাতে — উপরের 🎨 ডিজাইন স্টুডিওতে এই লেখা পেস্ট করো।")

st.divider()
st.subheader("🗂️ সাপ্তাহিক কন্টেন্ট প্ল্যান (৭ দিন)")
st.caption("কোন দিন কোন সিরিজ, কখন, কী আইডিয়া — এক ক্লিকে সাজানো ক্যালেন্ডার।")
if st.button("🗂️ সপ্তাহের প্ল্যান বানাও", use_container_width=True):
    with st.spinner("🗓️ সাজাচ্ছি..."):
        pl, nm = weekly_plan(engine)
    st.session_state["plan"] = pl
if st.session_state.get("plan"):
    st.markdown(f"<div class='card' style='white-space:pre-wrap;line-height:1.8'>{st.session_state['plan']}</div>", unsafe_allow_html=True)
    with st.expander("📋 প্ল্যান কপি"):
        st.code(st.session_state["plan"], language=None)

st.divider()
with st.expander("💰 আয় ও কৌশল (README থেকে — বাস্তবসম্মত নোটসহ)"):
    st.markdown("""এই সিরিজ-কৌশল ব্র্যান্ড গড়ে আয় বাড়াতে সাহায্য করে: Facebook Partner Program (ভিউ×CPM),
ফ্যান-সাবস্ক্রিপশন, ডিজিটাল প্রোডাক্ট, নিউজলেটার, স্পনসরশিপ।
**সৎ কথা:** README-র মাসিক আয়ের সংখ্যাগুলো আশাবাদী অনুমান — গ্যারান্টি নয়; ধারাবাহিকতা ও মানই আসল।
**এই অ্যাপ যা করে না:** অটো ফেসবুক-পোস্ট / দৈনিক শিডিউলার / analytics — HF Space সবসময় চালু থাকে না।
এগুলো চালাতে হলে তোমার পিসিতে আলাদা লোকাল টুল লাগবে (config.py যেভাবে বানানো)। এই অ্যাপ হলো **কন্টেন্টের ব্রেইন** —
লেখা ও পরিকল্পনা; পোস্ট করা তোমার হাতে (বা পরে লোকাল অটো-পোস্টার)।""")
st.caption("📖 পাঠ্য'র বারান্দা · ⚠️ AI লেখা পোস্টের আগে একবার পড়ে নিও — তোমার নিজের সুর মেশালে আরও ভালো হয়।")
