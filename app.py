from datetime import date
from decimal import Decimal

import pandas as pd
import streamlit as st

from agent import agent

st.title("AI SQL Analyst")
question = st.text_input("Ask a question about your shop data")

if st.button("Ask") and question:
    try:
        with st.spinner("Thinking..."):
            result = agent.invoke({"question": question})
    except Exception as e:
        st.error(f"Something went wrong: {e}")
        st.stop()

    if result["error"]:
        st.error("Sorry, I couldn't answer that.")
        st.stop()

    df = pd.DataFrame(result["rows"], columns=result["headers"])

    # Database money values arrive as Decimal; convert for charts
    for i in range(df.shape[1]):
        if len(df) and isinstance(df.iloc[0, i], Decimal):
            df[df.columns[i]] = df.iloc[:, i].astype(float)

    st.dataframe(df, hide_index=True)

    # Chart only when there is a label column and a number column
    if df.shape[1] == 2 and len(df) > 1 and pd.api.types.is_numeric_dtype(df.iloc[:, 1]):
        x, y = df.columns
        if isinstance(df.iloc[0, 0], date):
            st.line_chart(df, x=x, y=y)
        else:
            st.bar_chart(df, x=x, y=y)

    with st.expander("Show SQL"):
        st.code(result["sql"], language="sql")