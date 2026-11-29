import os
import json
import time
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"


def ask_ai(question):
    last_error = ""
    for attempt in range(1, 5):
        try:
            return client.models.generate_content(model=MODEL, contents=question).text, ""
        except Exception as error:
            last_error = str(error)
            time.sleep(20)
    return client.models.generate_content(
                model=MODEL,
                contents=question,
                config={"temperature": 0},
            ).text, ""


def clean_data(data, protected):
    data = data.copy()

    summary = (
        "Column types:\n" + data.dtypes.to_string() + "\n\n"
        "Empty boxes in each column:\n" + data.isna().sum().to_string() + "\n\n"
        "Percent empty in each column:\n" + (data.isna().mean() * 100).round().to_string() + "\n\n"
        "First 5 rows:\n" + data.head().to_string()
    )

    question = (
        "You are a data cleaning assistant. Look at this table summary. "
        "For every column that has empty boxes, choose ONE action from this list only: "
        "fill_median, fill_mode, fill_unknown, drop_column. "
        "Never choose drop_column for these protected columns: " + ", ".join(protected) + ". "
        "Rule: if a column is more than 50 percent empty and is not protected, choose drop_column. "
        "Reply with only a JSON object, with the column name as key and the action as value. "
        'Example: {"Age": "fill_median"}\n\n' + summary
    )

    text, problem = ask_ai(question)
    if text is None:
        return None, None, None, "Google AI did not answer after 4 tries. Details: " + problem

    try:
        plan = json.loads(text[text.find("{"): text.rfind("}") + 1])
    except Exception:
        return None, None, None, "The AI answered, but not in the format we asked for. It said: " + text[:300]

    report = []

    for column, action in plan.items():
        if column not in data.columns:
            continue

        is_number = pd.api.types.is_numeric_dtype(data[column])
        empty_percent = round(data[column].isna().mean() * 100)

        if action == "fill_median":
            if is_number:
                data[column] = data[column].fillna(data[column].median())
                report.append(column + ": filled with the median, because " + str(empty_percent) + "% was empty.")
            else:
                report.append(column + ": REFUSED fill_median, because this column is not numbers.")
        elif action == "fill_mode":
            data[column] = data[column].fillna(data[column].mode()[0])
            report.append(column + ": filled with the most common value.")
        elif action == "fill_unknown":
            data[column] = data[column].fillna("Unknown")
            report.append(column + ": filled with the word Unknown.")
        elif action == "drop_column":
            if column in protected:
                if is_number:
                    data[column] = data[column].fillna(data[column].median())
                    report.append(column + ": PROTECTED, so not dropped. Filled with the median instead. Please check by hand.")
                else:
                    data[column] = data[column].fillna("Unknown")
                    report.append(column + ": PROTECTED, so not dropped. Filled with Unknown instead. Please check by hand.")
            elif empty_percent > 50:
                data = data.drop(columns=[column])
                report.append(column + ": dropped, because " + str(empty_percent) + "% was empty.")
            else:
                report.append(column + ": REFUSED drop_column, because only " + str(empty_percent) + "% was empty.")
        else:
            report.append(column + ": skipped unknown action " + str(action))

    return data, plan, report, ""


st.title("Data Cleaning Agent")

uploaded = st.file_uploader("Upload a CSV file", type="csv")

if uploaded is not None:
    data = pd.read_csv(uploaded)

    st.write("Rows and columns:", data.shape)
    st.write("Empty boxes in each column:")
    st.write(data.isna().sum().rename("Empty boxes"))

    protected = st.multiselect("Columns that must never be dropped", list(data.columns))

    if st.button("Clean my data"):
        with st.spinner("The agent is thinking..."):
            cleaned, plan, report, problem = clean_data(data, protected)

        if cleaned is None:
            st.error("The AI did not answer properly. Please wait a minute and try again.")
            with st.expander("Technical details"):
                st.code(problem)
        else:
            st.session_state["cleaned"] = cleaned
            st.session_state["plan"] = plan
            st.session_state["report"] = report

    if "cleaned" in st.session_state:
        st.subheader("The AI's plan")
        st.write(st.session_state["plan"])

        st.subheader("What the agent did")
        for line in st.session_state["report"]:
            st.write("-", line)

        st.subheader("Clean data")
        st.write("Empty boxes left:", int(st.session_state["cleaned"].isna().sum().sum()))
        st.dataframe(st.session_state["cleaned"].head(10))

        st.download_button(
            "Download clean file",
            st.session_state["cleaned"].to_csv(index=False),
            "clean_data.csv",
            "text/csv",
        )