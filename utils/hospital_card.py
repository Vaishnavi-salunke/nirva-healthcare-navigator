import streamlit as st

def render_hospital_card(row, final_ai_score, insurance_score):

    st.markdown(
        f"""
        ## 🏥 {row['Facility Name']}

        - 🤖 AI Match: {final_ai_score}
        - ⭐ Healthcare: {round(row['Healthcare Score'], 2)}
        - 🚑 Emergency: {round(row['Emergency Score'], 2)}
        - 💳 Insurance: {insurance_score}/100
        - 📍 {row['Zone Name']}
        - 📏 {row['Distance (KM)']} KM Away
        """,

        unsafe_allow_html=True
    )