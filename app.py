import streamlit as st
import pandas as pd
from src.database import init_db, User, Question, Performance
from src.generator import ContentGenerator
from src.adaptive_engine import AdaptiveEngine
from src.ui_components import render_header, render_flashcard
import random

# Initialize DB and Logic
Session = init_db()
session = Session()
generator = ContentGenerator()
adaptive_engine = AdaptiveEngine(session)

st.set_page_config(page_title="Virtual Learning Assistant", page_icon="🧠", layout="wide")

# Sidebar Navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "Study Zone", "Quiz Mode"])

render_header()

# --- DASHBOARD ---
if page == "Dashboard":
    st.header("Your Learning Progress")
    
    # Mock user for demo
    user = session.query(User).filter_by(username="student1").first()
    if not user:
        user = User(username="student1")
        session.add(user)
        session.commit()
    
    # Fetch stats
    performances = session.query(Performance).filter_by(user_id=user.id).all()
    total_quizzes = len(performances)
    correct_answers = sum(1 for p in performances if p.is_correct)
    accuracy = (correct_answers / total_quizzes * 100) if total_quizzes > 0 else 0
    
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Questions", total_quizzes)
    col2.metric("Accuracy", f"{accuracy:.1f}%")
    col3.metric("Study Streak", "3 Days") # Mock data
    
    st.subheader("Recent Activity")
    if performances:
        df = pd.DataFrame([{
            "Date": p.timestamp, 
            "Result": "Correct" if p.is_correct else "Incorrect"
        } for p in performances[-10:]])
        st.table(df)
    else:
        st.info("No activity yet. Go to Study Zone or Quiz Mode!")

# --- STUDY ZONE ---
elif page == "Study Zone":
    st.header("Study Zone 📚")
    st.write("Upload your study material or paste text to generate flashcards.")
    
    input_method = st.radio("Input Method", ["Paste Text", "Upload File"])
    text_input = ""
    
    if input_method == "Paste Text":
        text_input = st.text_area("Paste your notes here:", height=200)
    else:
        uploaded_file = st.file_uploader("Choose a text file", type="txt")
        if uploaded_file is not None:
            text_input = str(uploaded_file.read(), "utf-8")
            
    if st.button("Generate Flashcards"):
        if text_input:
            with st.spinner("Generating flashcards..."):
                flashcards = generator.generate_flashcards(text_input)
                st.session_state['flashcards'] = flashcards
        else:
            st.warning("Please provide some text.")
            
    if 'flashcards' in st.session_state:
        st.subheader(f"Generated {len(st.session_state['flashcards'])} Flashcards")
        for i, card in enumerate(st.session_state['flashcards']):
            render_flashcard(card['front'], card['back'], i)

# --- QUIZ MODE ---
elif page == "Quiz Mode":
    st.header("Quiz Mode 📝")
    
    if 'quiz_questions' not in st.session_state:
        st.write("Generate a quiz from your study material.")
        text_input = st.text_area("Paste text for quiz generation:", height=150)
        
        if st.button("Start Quiz"):
            if text_input:
                questions = generator.generate_quiz(text_input)
                st.session_state['quiz_questions'] = questions
                st.session_state['current_q_index'] = 0
                st.session_state['score'] = 0
                st.rerun()
            else:
                st.warning("Please provide text.")
    else:
        questions = st.session_state['quiz_questions']
        index = st.session_state['current_q_index']
        
        if index < len(questions):
            q = questions[index]
            st.subheader(f"Question {index + 1}/{len(questions)}")
            st.write(q['question'])
            
            answer = st.radio("Choose an answer:", q['options'], key=f"q_{index}")
            
            if st.button("Submit Answer"):
                is_correct = (answer == q['answer'])
                if is_correct:
                    st.success("Correct! 🎉")
                    st.session_state['score'] += 1
                else:
                    st.error(f"Incorrect. The correct answer was: {q['answer']}")
                
                # Save performance
                # In a real app, we'd link this to a specific Question ID in DB
                # Here we just log a generic performance entry
                user = session.query(User).filter_by(username="student1").first()
                perf = Performance(user_id=user.id, question_id=None, is_correct=1 if is_correct else 0)
                session.add(perf)
                session.commit()
                
                st.session_state['current_q_index'] += 1
                if st.session_state['current_q_index'] < len(questions):
                    st.button("Next Question") # This button logic is tricky in Streamlit, usually need a rerun
                else:
                    st.balloons()
                    st.write(f"Quiz Complete! Score: {st.session_state['score']}/{len(questions)}")
                    if st.button("Restart"):
                        del st.session_state['quiz_questions']
                        st.rerun()
        else:
             st.write(f"Quiz Complete! Score: {st.session_state['score']}/{len(questions)}")
             if st.button("Take Another Quiz"):
                del st.session_state['quiz_questions']
                st.rerun()
