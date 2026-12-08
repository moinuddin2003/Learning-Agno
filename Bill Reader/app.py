import streamlit as st
from bill_rag import ask, build_agent, load_bill_text

st.set_page_config(page_title="K-Electric Bill Bot", page_icon="⚡")
st.title("⚡ K-Electric Bill Bot")
st.caption("Ask your question in English or Roman Urdu.")


@st.cache_resource  # agent aur index sirf ek dafa banenge
def get_agent():
    return build_agent()


@st.cache_data  # bill file sirf ek dafa parhi jayegi
def get_bill():
    return load_bill_text()


if "messages" not in st.session_state:
    st.session_state.messages = []

# pichli chat dobara dikhao (har rerun par)
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if question := st.chat_input("Your question"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer = ask(get_agent(), get_bill(), question)
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
