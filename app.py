import os
import feedparser
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from urllib.parse import quote_plus
from wordcloud import WordCloud, STOPWORDS

st.set_page_config(page_title="Rastreador de Notícias Jurídicas", layout="wide")

def fetch_google_news(query, days_back=7, max_items=30, lang='pt-BR', region='BR'):
    base = f"https://news.google.com/rss/search?q={quote_plus(query)}&hl={lang}&gl={region}&ceid={region}:{'pt-419' if lang.startswith('pt') else 'en'}"
    feed = feedparser.parse(base)
    cutoff = datetime.utcnow() - timedelta(days=days_back)
    items = []
    for e in feed.entries[:max_items]:
        published = None
        if hasattr(e, 'published_parsed') and e.published_parsed:
            published = datetime(*e.published_parsed[:6])
        if published and published < cutoff:
            continue
        items.append({
            'Título': e.title,
            'Link': e.link,
            'Fonte': getattr(getattr(e, 'source', None), 'title', '') or getattr(e, 'source', ''),
            'Data': published.date() if published else None
        })
    return pd.DataFrame(items)

st.title("📰 Rastreador de Notícias Jurídicas")
st.markdown("Pesquise temas jurídicos e visualize gráficos e nuvens de palavras com as tendências da mídia.")

query = st.text_input("Tema jurídico:", "CVM")
days_back = st.slider("Período (em dias):", 1, 30, 7)
max_items = st.slider("Máx. de notícias:", 5, 50, 20)

if st.button("Buscar Notícias"):
    df = fetch_google_news(query, days_back, max_items)
    
    if df.empty:
        st.warning("Nenhuma notícia encontrada.")
    else:
        st.success(f"Foram encontradas {len(df)} notícias sobre **{query}**.")
        st.dataframe(df)

        # Gráfico temporal
        st.subheader("📈 Notícias ao longo do tempo")
        df_tempo = df.dropna(subset=['Data']).groupby('Data').size().reset_index(name='Quantidade')
        fig1, ax1 = plt.subplots()
        ax1.plot(df_tempo['Data'], df_tempo['Quantidade'], marker='o')
        ax1.set_xlabel("Data")
        ax1.set_ylabel("Quantidade de Notícias")
        ax1.grid(True)
        st.pyplot(fig1)

        # Gráfico por fonte
        st.subheader("🗞️ Fontes das Notícias")
        df_fontes = df['Fonte'].value_counts().reset_index()
        df_fontes.columns = ['Fonte', 'Quantidade']
        fig2, ax2 = plt.subplots()
        ax2.bar(df_fontes['Fonte'], df_fontes['Quantidade'], color='orange')
        plt.xticks(rotation=45, ha="right")
        st.pyplot(fig2)

        # Nuvem de palavras
        st.subheader("☁️ Nuvem de Palavras")
        texto_total = " ".join(df['Título'].dropna()).lower()
        stopwords = set(STOPWORDS)
        stopwords.update(['de', 'da', 'do', 'em', 'para', 'com', 'por', 'dos', 'das'])
        wordcloud = WordCloud(width=1000, height=500, stopwords=stopwords, background_color='white').generate(texto_total)
        fig3, ax3 = plt.subplots()
        ax3.imshow(wordcloud, interpolation='bilinear')
        ax3.axis("off")
        st.pyplot(fig3)
