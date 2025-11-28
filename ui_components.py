import streamlit as st

def render_header():
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #4B0082;
        text-align: center;
        margin-bottom: 2rem;
    }
    </style>
    <div class="main-header">🧠 Virtual Learning Assistant</div>
    """, unsafe_allow_html=True)

def render_flashcard(term, definition, key):
    """
    Renders a flip card using Streamlit components or simple state.
    Since Streamlit doesn't have native flip cards, we use an expander or a toggle.
    """
    with st.container():
        st.markdown(f"### {term}")
        if st.button(f"Reveal Definition {key}", key=f"btn_{key}"):
            st.info(definition)

def render_progress_bar(value, label):
    st.progress(value)
    st.caption(label)
