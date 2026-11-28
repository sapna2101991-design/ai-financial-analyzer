import streamlit as st
import pandas as pd
from google import genai

# पेज का टाइटल और लेआउट सेट करें
st.set_page_config(page_title="AI Financial Analyzer", page_icon="📊", layout="wide")

st.title("📊 AI Financial & Sales Analyzer")
st.write("Upload your sales or expenses CSV/Excel file to get an instant AI-powered business report.")

# साइडबार में सेटिंग्स (API Key और भाषा का चुनाव)
with st.sidebar:
    st.header("⚙️ Settings / सेटिंग्स")
    api_key = st.text_input("Enter your Gemini API Key:", type="password")
    
    # रिपोर्ट की भाषा चुनने का विकल्प
    report_lang = st.selectbox(
        "Select Report Language / रिपोर्ट की भाषा चुनें:",
        ["English", "Hindi"]
    )
    
    st.info("This app calculates profit metrics, visualizes trends, and generates executive financial insights.")

# फाइल अपलोडर
uploaded_file = st.file_uploader("Choose a CSV or Excel file", type=["csv", "xlsx"])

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
        st.subheader("📋 Financial Data Overview")
        st.dataframe(df, use_container_width=True)

        if "Month" in df.columns and "Revenue" in df.columns:
            st.subheader("📈 Revenue & Profit Trend")
            chart_cols = [col for col in ["Revenue", "Expenses", "Net_Profit"] if col in df.columns]
            st.bar_chart(df.set_index("Month")[chart_cols])

        # AI रिपोर्ट जेनरेट करने का बटन
        if st.button("🚀 Generate AI Financial Report"):
            if not api_key:
                st.error("Please enter your Gemini API Key in the left sidebar first.")
            else:
                with st.spinner("AI is analyzing your financial data..."):
                    client = genai.Client(api_key=api_key)
                    data_summary = df.to_string(index=False)

                    # चुनी हुई भाषा के अनुसार प्रॉम्प्ट तैयार करें
                    if report_lang == "English":
                        prompt = f"""
                        You are an experienced financial analyst. Analyze the business data given below:

                        {data_summary}

                        Please prepare a concise and professional report in English covering these points:
                        1. Summary of key financial figures (total revenue, total expenses, net profit, and overall margin).
                        2. Best and weakest performing periods with probable business reasons.
                        3. 3 practical, data-driven recommendations to increase profit over the next quarter.
                        """
                    else:
                        prompt = f"""
                        आप एक अनुभवी फाइनेंशियल एनालिस्ट हैं। नीचे दिए गए बिज़नेस डेटा का विश्लेषण करें:

                        {data_summary}

                        कृपया हिंदी में निम्नलिखित बिंदुओं पर एक संक्षिप्त और प्रोफेशनल रिपोर्ट तैयार करें:
                        1. मुख्य वित्तीय आंकड़ों (कुल रेवेन्यू, कुल खर्च, नेट प्रॉफिट और मार्जिन) का सारांश।
                        2. सबसे अच्छे और सबसे कमजोर प्रदर्शन वाले महीनों का विश्लेषण (संभावित कारणों सहित)।
                        3. अगले 3 महीनों में मुनाफा बढ़ाने के लिए 3 प्रैक्टिकल सुझाव।
                        """

                    # Auto-Backup मॉडल लॉजिक (ताकि 503 High Demand एरर न आए)
                    try:
                        response = client.models.generate_content(
                            model="gemini-3.8-flash",
                            contents=prompt,
                        )
                    except Exception:
                        response = client.models.generate_content(
                            model="gemini-3.8-flash-lite",
                            contents=prompt,
                        )

                    st.subheader(f"🤖 AI Financial Report ({report_lang})")
                    st.markdown(response.text)

    except Exception as e:
        st.error(f"Error processing file or generating report: {e}")
