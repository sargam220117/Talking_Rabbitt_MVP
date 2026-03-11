import streamlit as st
import pandas as pd
import plotly.express as px
from groq import Groq
import ast
import os

st.title("Talking Rabbitt MVP")
st.write("Upload a sales CSV and ask questions!")

# For deployment, Streamlit uses st.secrets to securely hide your key
try:
    api_key = st.secrets.get("GROQ_API_KEY", "")
except Exception:
    api_key = ""

# If the key is not in secrets, ask for it (for local testing)
if not api_key:
    api_key = st.sidebar.text_input("Groq API Key (Required for local test)", type="password")
    if not api_key:
        st.sidebar.markdown("Get a completely free API key at [console.groq.com](https://console.groq.com/keys)")

uploaded_file = st.file_uploader("Upload Sales CSV", type=["csv"])

if uploaded_file and api_key:
    df = pd.read_csv(uploaded_file)
    st.dataframe(df.head())
    
    question = st.text_input("Ask a question about your data:")
    
    if question:
        client = Groq(api_key=api_key)
        prompt = f"""
        Data columns: {', '.join(df.columns.tolist())}
        Data sample:
        {df.head(3).to_string()}
        
        Question: {question}
        
        Provide a short answer. 
        Then, provide a Python dictionary for a chart with keys 'type' (bar or line), 'x' (column name), 'y' (column name).
        Format exactly like this:
        Answer: [your answer]
        Chart: {{"type": "bar", "x": "col1", "y": "col2"}}
        """
        
        with st.spinner("Talking to data..."):
            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0
            )

            result = response.choices[0].message.content
            
            # The LLM returns Answer and Chart dictated by the prompt
            ans_part, chart_part = result.split("Chart:")
            
            st.write(ans_part.replace("Answer:", "").strip())
            
            try:
                chart_dict = ast.literal_eval(chart_part.strip())
                if chart_dict['type'] == 'bar':
                    fig = px.bar(df, x=chart_dict['x'], y=chart_dict['y'])
                    st.plotly_chart(fig)
                else:
                    fig = px.line(df, x=chart_dict['x'], y=chart_dict['y'])
                    st.plotly_chart(fig)
            except:
                st.write("Could not generate chart from data.")

elif not api_key:
    st.sidebar.warning("Please enter your Groq API key.")
