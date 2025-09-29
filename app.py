# finndy_india.py
import os
import json
import requests
import gradio as gr
import yfinance as yf
import plotly.graph_objs as go
import wikipedia
from textblob import TextBlob
from dotenv import load_dotenv
from typing import Tuple, Optional

# Load environment
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")  # required
CHAT_LOG_FILE = "chat_log_india.json"

# Default fallback model id (used only if discovery fails)
FALLBACK_MODEL = "llama3-8b-8192"

# Ensure chat log exists
if not os.path.exists(CHAT_LOG_FILE):
    with open(CHAT_LOG_FILE, "w") as f:
        json.dump([], f)

# ----------------- Utilities -----------------
def load_history():
    try:
        with open(CHAT_LOG_FILE, "r") as f:
            raw = json.load(f)
            if isinstance(raw, list):
                return raw
    except Exception:
        pass
    return []

def save_message(user_msg: str, bot_reply: str):
    try:
        h = load_history()
        h.append([user_msg, bot_reply])
        with open(CHAT_LOG_FILE, "w") as f:
            json.dump(h, f, indent=2)
    except Exception:
        pass

# ----------------- Groq: discover & call -----------------
def discover_model() -> Optional[str]:
    if not GROQ_API_KEY:
        return None
    try:
        url = "https://api.groq.com/openai/v1/models"
        headers = {"Authorization": f"Bearer {GROQ_API_KEY}"}
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        data = r.json()
        # defensively parse model list
        items = data.get("data") if isinstance(data, dict) and data.get("data") else (data if isinstance(data, list) else [])
        for m in items:
            mid = m.get("id") if isinstance(m, dict) else (m if isinstance(m, str) else None)
            if not mid:
                continue
            ml = mid.lower()
            if "llama" in ml or "instruct" in ml or "finetune" in ml:
                return mid
        # fallback to first model id
        for m in items:
            mid = m.get("id") if isinstance(m, dict) else (m if isinstance(m, str) else None)
            if mid:
                return mid
    except Exception:
        return None
    return None

ACTIVE_MODEL = discover_model() or FALLBACK_MODEL
print("Active Groq model:", ACTIVE_MODEL)

def extract_text(j: dict) -> str:
    # tolerant extraction from possible response shapes
    out = j.get("output") or j.get("outputs") or j.get("choices")
    parts = []
    if isinstance(out, list):
        for item in out:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict):
                if "content" in item:
                    c = item["content"]
                    if isinstance(c, list):
                        for ci in c:
                            if isinstance(ci, dict) and "text" in ci:
                                parts.append(ci["text"])
                            elif isinstance(ci, str):
                                parts.append(ci)
                    elif isinstance(c, str):
                        parts.append(c)
                if "message" in item and isinstance(item["message"], dict):
                    m = item["message"].get("content") or item["message"].get("text")
                    if isinstance(m, str):
                        parts.append(m)
                if "text" in item and isinstance(item["text"], str):
                    parts.append(item["text"])
    if parts:
        return "\n".join(parts)
    choices = j.get("choices")
    if choices and isinstance(choices, list):
        try:
            return choices[0].get("message", {}).get("content", "") or str(choices[0])
        except Exception:
            pass
    return "⚠️ Couldn't parse model response."

def query_groq(prompt: str) -> str:
    if not GROQ_API_KEY:
        return "⚠️ GROQ API key missing. Set GROQ_API_KEY in .env."
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}

    # Try responses endpoint
    try:
        url = "https://api.groq.com/openai/v1/responses"
        payload = {"model": ACTIVE_MODEL, "instructions": "You are Finndy, a helpful Indian-stock financial assistant. Keep answers concise.", "input": prompt, "max_output_tokens": 400}
        r = requests.post(url, headers=headers, json=payload, timeout=30)
        if r.status_code == 200:
            return extract_text(r.json())
        resp_err = f"Responses API returned {r.status_code}: {r.text}"
    except Exception as e:
        resp_err = f"Responses API error: {e}"

    # Fallback to chat endpoint
    try:
        url2 = "https://api.groq.com/openai/v1/chat/completions"
        payload2 = {"model": ACTIVE_MODEL, "messages": [{"role":"system","content":"You are Finndy, a helpful Indian-stock financial assistant."},{"role":"user","content":prompt}], "temperature":0.5, "max_tokens":400}
        r2 = requests.post(url2, headers=headers, json=payload2, timeout=30)
        if r2.status_code == 200:
            return extract_text(r2.json())
        return f"⚠️ Groq error. {resp_err}. Chat returned {r2.status_code}: {r2.text}"
    except Exception as e2:
        return f"⚠️ Groq both endpoints failed. {resp_err}. Chat error: {e2}"

# ----------------- Indian stock helpers -----------------
def get_stock_data_india(symbol: str):
    """
    Try ticker variants typical for India: exact, .NS (NSE), .BO (BSE).
    Return the first non-empty dataframe or None.
    """
    candidates = []
    s = symbol.strip().upper()
    if "." in s:
        candidates = [s]
    else:
        candidates = [s, s + ".NS", s + ".BO"]
    for c in candidates:
        try:
            t = yf.Ticker(c)
            df = t.history(period="6mo", interval="1d")
            if df is not None and not df.empty and "Close" in df.columns and not df["Close"].isnull().all():
                # normalize index timezone
                try:
                    if hasattr(df.index, "tz"):
                        df.index = df.index.tz_localize(None)
                except Exception:
                    pass
                df = df.dropna(subset=["Close"])
                df["SMA_20"] = df["Close"].rolling(window=20).mean()
                df["EMA_20"] = df["Close"].ewm(span=20).mean()
                return df, c
        except Exception:
            continue
    return None, None

def plot_chart_dict(df, sym: str):
    x = [d.isoformat() if hasattr(d, "isoformat") else d for d in df.index]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=df["Close"].tolist(), mode="lines", name=f"{sym} Close"))
    if "SMA_20" in df:
        fig.add_trace(go.Scatter(x=x, y=df["SMA_20"].tolist(), mode="lines", name="SMA 20", line=dict(dash="dash")))
    if "EMA_20" in df:
        fig.add_trace(go.Scatter(x=x, y=df["EMA_20"].tolist(), mode="lines", name="EMA 20", line=dict(dash="dot")))
    fig.update_layout(title=f"{sym} (India) — Price & Indicators", template="plotly_dark")
    return fig.to_dict()

# ----------------- Wikipedia company lookup -----------------
def wiki_company_summary(symbol_or_name: str) -> Tuple[str, str]:
    # If ticker, try to get company name from yfinance
    query = symbol_or_name.strip()
    try:
        if "." in query or query.isupper():
            info = yf.Ticker(query).info
            if isinstance(info, dict):
                possible = info.get("longName") or info.get("shortName")
                if possible:
                    query = possible
    except Exception:
        pass
    try:
        results = wikipedia.search(query, results=5)
        if not results:
            return f"No Wikipedia page found for '{query}'.", "Neutral"
        # prefer exact match
        chosen = None
        for r in results:
            if r.lower() == query.lower():
                chosen = r
                break
        if not chosen:
            chosen = results[0]
        summary = wikipedia.summary(chosen, sentences=4)
        page = wikipedia.page(chosen, auto_suggest=False)
        url = page.url if hasattr(page, "url") else ""
        md = f"**{chosen}**\n\n{summary}\n\n[Read more on Wikipedia]({url})"
        polarity = TextBlob(summary).sentiment.polarity if summary else 0.0
        sentiment = "🟢 Positive" if polarity > 0.1 else ("🔴 Negative" if polarity < -0.1 else "🟡 Neutral")
        return md, sentiment
    except wikipedia.exceptions.DisambiguationError as e:
        opts = e.options[:5]
        return f"Disambiguation: multiple pages found for '{query}'. Try being more specific. Examples: {opts}", "Neutral"
    except wikipedia.exceptions.PageError:
        return f"Wikipedia page not found for '{query}'.", "Neutral"
    except Exception as e:
        return f"⚠️ Wikipedia error: {e}", "Neutral"

# ----------------- Multi compare for Indian tickers -----------------
def compare_india_csv(ticker_csv: str):
    tickers = [t.strip().upper() for t in (ticker_csv or "").split(",") if t.strip()]
    if not tickers:
        return {}
    fig = go.Figure()
    any_trace = False
    for t in tickers:
        df, used = get_stock_data_india(t)
        if df is None:
            continue
        x = [d.isoformat() if hasattr(d, "isoformat") else d for d in df.index]
        fig.add_trace(go.Scatter(x=x, y=df["Close"].tolist(), mode="lines", name=used))
        any_trace = True
    if not any_trace:
        return {}
    fig.update_layout(title="India Multi-Stock Comparison (Close Price)", template="plotly_dark")
    return fig.to_dict()

# ----------------- Handlers -----------------
def chat_handler(message: str, history):
    if not message or not message.strip():
        return history, history
    # if message is an Indian-ticker query like $HAL or $RELIANCE use auto mapping
    if message.strip().startswith("$"):
        parts = [p.replace("$","").strip().upper() for p in message.split() if p.strip().startswith("$")]
        prompt = f"Provide a concise technical + fundamental overview for these Indian tickers: {', '.join(parts)}. Mention risks and key points."
    else:
        prompt = message
    reply = query_groq(prompt)
    save_message(message, reply)
    hist = history if isinstance(history, list) else []
    hist.append([message, reply])
    return hist, hist

def render_single(ticker: str):
    if not ticker or not ticker.strip():
        return "Please enter an Indian ticker (e.g. RELIANCE.NS or TCS.NS) or plain symbol like RELIANCE / TCS.", "Neutral", {}
    df, used = get_stock_data_india(ticker.strip().upper())
    if df is None:
        return f"No price data found for '{ticker}'. Try adding .NS (NSE) or .BO (BSE) or check the symbol.", "Neutral", {}
    fig = plot_chart_dict(df, used)
    wiki_md, sentiment = wiki_company_summary(used)
    return wiki_md, sentiment, fig

def render_multi(ticker_csv: str):
    fig = compare_india_csv(ticker_csv)
    return fig

# ----------------- Gradio UI -----------------
css = """
.gradio-container { background: linear-gradient(180deg,#071126,#041022); color:#e6eef8; font-family: Inter, Arial; }
.chatbox { min-height: 300px; }
"""
with gr.Blocks(theme=gr.themes.Soft(), css=css) as demo:
    gr.Markdown("# 🇮🇳 Finndy — Indian Stock Market Companion")
    gr.Markdown("Type Indian tickers like `RELIANCE.NS`, `TCS.NS` or just `RELIANCE` and the app will try NSE/BSE. Use `$` for quick ticker queries in chat.")

    with gr.Row():
        home_btn = gr.Button("🏠 Chat")
        single_btn = gr.Button("📈 Single Stock (India)")
        multi_btn = gr.Button("📊 Compare Multiple (India)")

    state = gr.State(load_history())

    # Chat Page
    with gr.Column(visible=True) as chat_page:
        chatbot = gr.Chatbot(label="Finndy Chat", height=360)
        user_msg = gr.Textbox(placeholder="Ask about a company or type $RELIANCE ...", label="Your Message")
        send_btn = gr.Button("Send")
        send_btn.click(chat_handler, [user_msg, state], [chatbot, state])
        user_msg.submit(chat_handler, [user_msg, state], [chatbot, state])

    # Single stock analysis page
    with gr.Column(visible=False) as single_page:
        ticker_input = gr.Textbox(label="Enter Indian Ticker (e.g. RELIANCE.NS or TCS.NS or just RELIANCE)")
        wiki_display = gr.Markdown()
        sentiment_display = gr.Label()
        chart_display = gr.Plot()
        show_btn = gr.Button("🔎 Show India Analysis")
        show_btn.click(render_single, ticker_input, [wiki_display, sentiment_display, chart_display])

    # Multi compare page
    with gr.Column(visible=False) as multi_page:
        multi_input = gr.Textbox(label="Enter multiple tickers (comma separated) e.g. RELIANCE.NS, TCS.NS, HDFC.NS")
        multi_plot = gr.Plot()
        compare_btn = gr.Button("Compare")
        compare_btn.click(render_multi, multi_input, multi_plot)

    def show_chat(): return gr.update(visible=True), gr.update(visible=False), gr.update(visible=False)
    def show_single(): return gr.update(visible=False), gr.update(visible=True), gr.update(visible=False)
    def show_multi(): return gr.update(visible=False), gr.update(visible=False), gr.update(visible=True)

    home_btn.click(show_chat, outputs=[chat_page, single_page, multi_page])
    single_btn.click(show_single, outputs=[chat_page, single_page, multi_page])
    multi_btn.click(show_multi, outputs=[chat_page, single_page, multi_page])

demo.launch()
