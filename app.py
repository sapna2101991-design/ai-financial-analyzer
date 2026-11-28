import streamlit as st
import pandas as pd
from google import genai

# पेज का टाइटल और लेआउट सेट करें
st.set_page_config(page_title="AI Financial Analyzer", page_icon="📊", layout="wide")

st.title("📊 AI फाइनेंशियल और सेल्स एनालाइज़र")
st.write("अपनी सेल्स या खर्चों की CSV या Excel फाइल अपलोड करें और AI से तुरंत बिज़नेस रिपोर्ट पाएं।")

# साइडबार में API Key इनपुट लें (ताकि कोड सुरक्षित रहे)
with st.sidebar:
    st.header("⚙️ सेटिंग्स")
    api_key = st.text_input("अपनी Gemini API Key डालें:", type="password")
    st.info("यह ऐप आपके डेटा का विश्लेषण करके मुनाफा, ट्रेंड्स और बिज़नेस सुझाव तैयार करता है।")

# फाइल अपलोडर
uploaded_file = st.file_uploader("CSV या Excel फाइल चुनें", type=["csv", "xlsx"])

if uploaded_file is not None:
    try:
        # फाइल के प्रकार के अनुसार डेटा पढ़ें
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        # अगर Revenue और Expenses कॉलम हैं, तो ऑटोमैटिक Profit निकालें
        if "Revenue" in df.columns and "Expenses" in df.columns:
            df["Net_Profit"] = df["Revenue"] - df["Expenses"]
            df["Profit_Margin_%"] = round((df["Net_Profit"] / df["Revenue"]) * 100, 2)

        # डेटा टेबल और चार्ट दिखाएं
        st.subheader("📋 आपका फाइनेंशियल डेटा")
        st.dataframe(df, use_container_width=True)

        if "Month" in df.columns and "Revenue" in df.columns:
            st.subheader("📈 रेवेन्यू और मुनाफे का ट्रेंड")
            chart_cols = [col for col in ["Revenue", "Expenses", "Net_Profit"] if col in df.columns]
            st.bar_chart(df.set_index("Month")[chart_cols])

        # AI रिपोर्ट जेनरेट करने का बटन
        if st.button("🚀 AI फाइनेंशियल रिपोर्ट तैयार करें"):
            if not api_key:
                st.error("कृपया पहले बाईं तरफ (Sidebar) में अपनी Gemini API Key डालें।")
            else:
                with st.spinner("AI डेटा का विश्लेषण कर रहा है..."):
                    client = genai.Client(api_key=api_key)
                    data_summary = df.to_string(index=False)

                    prompt = f"""
                    आप एक अनुभवी फाइनेंशियल एनालिस्ट हैं। नीचे दिए गए बिज़नेस डेटा का विश्लेषण करें:

                    {data_summary}

                    कृपया निम्नलिखित बिंदुओं पर एक संक्षिप्त और प्रोफेशनल रिपोर्ट तैयार करें:
                    1. मुख्य वित्तीय आंकड़ों (रेवेन्यू, खर्च, मुनाफा) का सारांश।
                    2. डेटा में दिख रहे सबसे महत्वपूर्ण ट्रेंड्स या उतार-चढ़ाव।
                    3. बिज़नेस की ग्रोथ और मुनाफा बढ़ाने के लिए 3 प्रैक्टिकल सुझाव।
                    """

                    response = client.models.generate_content(
                        model="gemini-3.8-flash",
                        contents=prompt,
                    )

                    st.subheader("🤖 AI एनालिसिस रिपोर्ट")
                    st.markdown(response.text)

    except Exception as e:
        st.error(f"फाइल पढ़ने में समस्या आई: {e}")
