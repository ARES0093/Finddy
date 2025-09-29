# Finddy
Finndy is an AI-powered dashboard and chatbot built specifically for the Indian stock market (NSE/BSE). It combines a conversational AI, powered by Groq's LLaMA-3, with a comprehensive analysis toolkit.

# 🇮🇳 Finndy: Your AI Companion for the Indian Stock Market

**Finndy** is an all-in-one financial dashboard and AI chatbot designed specifically for the Indian stock market (NSE & BSE). It seamlessly integrates real-time stock data, interactive technical charts, fundamental company summaries, and a powerful conversational AI to provide a comprehensive analysis toolkit for retail investors.

---

## 1. Project Overview 📝

Navigating the Indian stock market requires access to diverse information, from price charts to company fundamentals. Finndy centralizes these tools into a single, intuitive web interface. It functions as a multi-tool platform where users can have a natural language conversation with a financial AI, perform a deep-dive analysis on any single Indian stock, or compare the performance of multiple stocks side-by-side. It is built to be a fast, reliable, and accessible companion for anyone interested in Indian equities.

---

## 2. The Problem 🤔

Indian retail investors and traders often face several challenges:
* **Information Overload & Fragmentation:** Critical data is scattered across numerous websites and apps—one for charting, another for fundamental data, and a third for market news. This creates a disjointed and inefficient workflow.
* **Market-Specific Nuances:** Generic global finance platforms often handle Indian stock tickers improperly, failing to distinguish between NSE (`.NS`) and BSE (`.BO`) listings, leading to confusion and errors.
* **High Barrier to Entry:** Professional-grade financial terminals are powerful but come with steep learning curves and high subscription costs, making them inaccessible to the average investor.

---

## 3. The Solution ✨

Finndy provides a **unified, India-centric, and user-friendly** solution:
* **✅ All-in-One Dashboard:** It combines an AI chatbot, single-stock analysis with technical indicators, and a multi-stock comparison tool into one clean interface. No more tab-switching.
* **🇮🇳 Built for India:** Finndy is designed to intelligently handle Indian tickers. Enter a symbol like `RELIANCE`, and it automatically searches for `RELIANCE.NS` and `RELIANCE.BO`, finding the correct data without manual input.
* **🤖 Democratized Financial Analysis:** By combining powerful open-source libraries and fast LLM APIs, Finndy offers sophisticated analysis tools for free, making data-driven investing more accessible to everyone.

---

## 4. Technical Approach 🛠️

Finndy is built on a robust and resilient technical architecture:
* **Modular Gradio UI:** The application uses a multi-page design within a single script. **Gradio** `Column` visibility is toggled to create a seamless user experience between the Chat, Single Stock, and Multi-Stock "pages."
* **Intelligent Ticker Resolution:** The `get_stock_data_india` function automatically attempts to resolve plain stock symbols (e.g., `TCS`) by appending the appropriate Indian market suffixes (`.NS`, `.BO`), making the tool highly intuitive.
* **Data Enrichment Pipeline:** For single-stock analysis, Finndy executes a data pipeline:
    1.  Fetches historical price data from **`yfinance`**.
    2.  Calculates SMA & EMA indicators and plots an interactive chart with **`Plotly`**.
    3.  Fetches a qualitative company summary from the **`Wikipedia API`**.
    4.  Performs sentiment analysis on the summary using **`TextBlob`**.
* **Resilient LLM Integration:** The `query_groq` function is engineered for reliability. It features dynamic model discovery and a fallback mechanism, trying a primary Groq API endpoint before switching to a secondary one on failure.
* **Persistent Chat State:** Conversations with the Finndy chatbot are automatically saved to a local `chat_log_india.json` file, allowing users to close the application and resume their chat history in a later session.

---

## 5. Key Features 🚀

* **📊 Three-in-One Toolkit:**
    * **AI Chatbot:** Ask complex financial questions in natural language.
    * **Single Stock Deep-Dive:** View price charts, technical indicators, and fundamental summaries.
    * **Multi-Stock Comparison:** Plot the price performance of multiple stocks on a single chart.
* **🇮🇳 India-Smart Ticker Handling:** Enter plain symbols like `INFY` or `HDFCBANK` and let Finndy find the correct NSE/BSE ticker.
* **📈 Interactive Technical Charts:** `Plotly`-powered charts display 6 months of price history along with 20-day Simple and Exponential Moving Averages (SMA & EMA).
* **📝 On-Demand Fundamental Analysis:** Get a Wikipedia-sourced company summary and a `TextBlob`-powered sentiment score (Positive/Neutral/Negative) instantly.
* **💬 Persistent Chat History:** Your conversation with the chatbot is saved locally, so you never lose context.
* **⚡ Fast & Conversational AI:** Leverages the speed of **Groq's LLaMA-3** for real-time answers. Includes a `$` shortcut (e.g., `$RELIANCE`) for quick ticker analysis in chat.

---

## 6. Project Workflow 🌊

1.  **User Selects a Tool:** The user clicks one of the three main buttons: "Chat", "Single Stock", or "Compare Multiple".
2.  **Interaction Flow:**
    * **Chat:** The user types a message. The `chat_handler` sends the prompt to the `query_groq` function, receives the LLM's response, displays it in the UI, and saves the exchange to the JSON log file.
    * **Single Stock Analysis:** The user enters a ticker. The `render_single` function orchestrates calls to `get_stock_data_india` and `wiki_company_summary`. The resulting chart, markdown text, and sentiment label are then returned to the Gradio interface.
    * **Multi-Stock Comparison:** The user enters a comma-separated list of tickers. The `render_multi` function iterates through them, fetching data for each and adding its price history as a new trace to a single `Plotly` chart.

---

## 7. Tech Stack 💻

| Component                  | Technology/Library                                 |
| -------------------------- | -------------------------------------------------- |
| **Language** | `Python`                                           |
| **Web UI Framework** | `Gradio`                                           |
| **LLM Backend** | `Groq API (LLaMA-3)`                               |
| **Stock Data Source** | `yfinance`                                         |
| **Interactive Charting** | `Plotly`                                           |
| **Fundamental Data Source**| `Wikipedia API`                                    |
| **Sentiment Analysis** | `TextBlob`                                         |
| **API Client** | `requests`                                         |
| **Environment Management** | `python-dotenv`                                    |

---

## 8. Setup and Installation ⚙️

Follow these steps to get Finndy running on your local machine.

**Prerequisites:**
* Python 3.9+
* A free API key from [Groq](https://console.groq.com/keys)

**Steps:**

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/ARES0093/Finndy-India.git](https://github.com/ARES0093/Finndy-India.git)
    cd Finndy-India
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    # For Windows
    python -m venv venv
    .\venv\Scripts\activate

    # For macOS/Linux
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install the required dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Download TextBlob Corpora:**
    Run this one-time command to download the necessary data for sentiment analysis.
    ```bash
    python -m textblob.download_corpora
    ```

5.  **Set up your environment file:**
    * Create a file named `.env` in the project's root directory.
    * Add your Groq API key to this file:
        ```
        GROQ_API_KEY="your_groq_api_key_here"
        ```

---

## 9. How to Run ▶️

Once the setup is complete, start the application with this command:

```bash
python finndy_india.py
```

---


## 10.  Future Improvements 💡
- Fundamental Data Ratios: Integrate yfinance to pull and display key financial metrics (P/E, P/B, ROE, Debt-to-Equity) for stocks.

- Live News Integration: Add a new tab to fetch and display recent news articles for a selected company from an Indian financial news source.

- Advanced Charting Options: Allow users to change the time period (1M, 1Y, 5Y) and add more technical indicators to the charts.

- Portfolio Tracking: Implement a feature to create and track a mock portfolio to monitor performance over time.

- PDF Report Export: Add a button to export the single-stock analysis view as a downloadable PDF report.
