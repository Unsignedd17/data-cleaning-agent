import streamlit as st
import pandas as pd

st.title("Data Cleaning Agent")

uploaded = st.file_uploader("Upload a CSV file", type="csv")

if uploaded is not None:
    data = pd.read_csv(uploaded)

    st.write("Rows and columns:", data.shape)

    st.write("Empty boxes in each column:")
    st.write(data.isna().sum())

    st.write("First 10 rows:")
    st.dataframe(data.head(10))