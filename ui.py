import streamlit as st
import requests
import pandas as pd
import io
import time

API_BASE_URL = "http://localhost:5000/api"

st.set_page_config(
    page_title="Automated ML Analyzer & Documentor",
    page_icon="",
    layout="wide"
)

st.markdown("""
    <style>
    .main {
        background-color: #f8fafc;
    }
    [data-testid="stMetric"] {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgb(0 0 0 / 0.1);
        border-left: 5px solid #4F46E5;
    }
    [data-testid="stMetricLabel"] {
        color: #64748b !important;
        font-weight: 600 !important;
        text-transform: uppercase;
        font-size: 0.8rem;
    }
    [data-testid="stMetricValue"] {
        color: #1e293b !important;
        font-weight: 700 !important;
    }
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        height: 3.5em;
        background-color: #4F46E5;
        color: white;
        font-weight: bold;
        border: none;
        transition: all 0.2s;
    }
    .stButton>button:hover {
        background-color: #4338CA;
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgb(79 70 229 / 0.4);
    }
    .section-header {
        font-family: 'Inter', sans-serif;
        font-weight: 800;
        color: #1e293b;
        margin-top: 2.5rem;
        margin-bottom: 1.5rem;
        padding-bottom: 0.5rem;
        border-bottom: 3px solid #e2e8f0;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    </style>
    """, unsafe_allow_html=True)
st.title("Automated AI Model Analyzer & Documentor")
st.markdown("Upload your dataset and get an automated ML analysis report with AI-generated research documentation.")
with st.sidebar:
    st.header("Analysis Parameters")
    domain = st.text_input("Analysis Domain", placeholder="e.g., Healthcare, Finance, E-commerce")
    report_format = st.selectbox("Report Format Style", ["Standard Research", "Executive Summary", "Technical Documentation"])
    
    st.divider()
    st.info("Ensure your data contains numerical columns for regression analysis.")
uploaded_file = st.file_uploader("Upload CSV or Excel dataset", type=["csv", "xlsx"])

if uploaded_file is not None:
    df_preview = None
    try:
        if uploaded_file.name.endswith('.csv'):
            df_preview = pd.read_csv(uploaded_file)
        else:
            df_preview = pd.read_excel(uploaded_file)
        
        with st.expander("Show Data Preview"):
            st.dataframe(df_preview.head(5))
            st.write(f"Shape: {df_preview.shape[0]} rows, {df_preview.shape[1]} columns")
            
    except Exception as e:
        st.error(f"Error reading file: {e}")

    # Analyze Button
    if st.button("Analyze and Generate Report"):
        if not domain:
            st.warning("Please provide a domain for the report.")
        else:
            with st.spinner("Analyzing data and generating models..."):
                try:
                    # Prepare file for requests
                    files = {'file': (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    data = {'domain': domain, 'format': report_format}
                    response = requests.post(f"{API_BASE_URL}/analyze", files=files, data=data)
                    if response.status_code == 200:
                        payload = response.json()
                        if payload.get("status") == "success":
                            results = payload["results"]
                            report_filename = payload["report_filename"]
                            st.success("Analysis Complete!")
                            st.markdown("<h2 class='section-header'>EDA Summary</h2>", unsafe_allow_html=True)
                            eda = results["eda"]
                            m1, m2, m3 = st.columns(3)
                            m1.metric("Rows", eda["n_rows"])
                            m2.metric("Columns", eda["n_cols"])
                            m3.metric("Models Evaluations", len(results["models"]))                           
                            st.subheader("Missing Values Count")
                            missing_df = pd.DataFrame(list(eda["missing_values"].items()), columns=["Column", "Missing Count"])
                            st.dataframe(missing_df, use_container_width=True)
                            st.markdown("<h2 class='section-header'>Best Fit Model</h2>", unsafe_allow_html=True)
                            best = results["best_fit_model"]
                            col1, col2, col3, col4 = st.columns(4)
                            col1.metric("Algorithm", best["model_name"])
                            col2.metric("R² Score", best["R2"])
                            col3.metric("MAE", best["MAE"])
                            col4.metric("MARD", best["MARD"])
                            st.markdown("<h2 class='section-header'>Runner-up Models</h2>", unsafe_allow_html=True)
                            runner_ups_df = pd.DataFrame(results["runner_ups"])
                            st.dataframe(runner_ups_df, use_container_width=True)
                            st.markdown("<hr/>", unsafe_allow_html=True)
                            st.subheader("Generate AI-Assisted PDF Report")
                         
                            download_url = f"{API_BASE_URL}/download/{report_filename}"
                            pdf_response = requests.get(download_url)
                            
                            if pdf_response.status_code == 200:
                                st.download_button(
                                    label="Download Full AI PDF Report",
                                    data=pdf_response.content,
                                    file_name=report_filename,
                                    mime="application/pdf"
                                )
                            else:
                                st.error("Failed to fetch report for download.")
                        else:
                            st.error(f"Analysis failed: {payload.get('message')}")
                    else:
                        st.error(f"API Error (Status {response.status_code}): {response.text}")                       
                except Exception as e:
                    st.error(f"An error occurred during communication with the server: {e}")
else:
    st.info("Please upload a file to begin.")
