import os
import streamlit as st
import pandas as pd

from studdybuddyai.generator.question_generator import QuestionGenerator

def rerun():
    st.session_state['return_trigger'] = not st.session_state.get('return_trigger', False)

class QuizManager:
    def __init__(self):
        # Initialize session state keys if they don't exist
        if 'questions' not in st.session_state:
            st.session_state.questions = []
        if 'user_answers' not in st.session_state:
            st.session_state.user_answers = {}  # Dictionary is better for key-tracking
        if 'results' not in st.session_state:
            st.session_state.results = []

    @property
    def questions(self):
        return st.session_state.get('questions', [])

    @property
    def results(self):
        return st.session_state.get('results', [])

    def generate_questions(self, generator: QuestionGenerator, topic: str, difficulty: str, question_type: str, num_questions: int):
        st.session_state.questions = []
        st.session_state.user_answers = {}

        for key in list(st.session_state.keys()):
            if key.startswith("user_ans_"):
                del st.session_state[key]

        try:
            for _ in range(num_questions):
                if question_type == "Multiple Choice":
                    question = generator.generate_mcq(topic, difficulty.lower())
                    st.session_state.questions.append({
                        'type': 'MCQ',
                        'question': question.question,
                        'options': question.options,
                        'correct_answer': question.correct_answer
                    })
                else:
                    question = generator.generate_fill_blank(topic, difficulty.lower())

                    st.session_state.questions.append({
                        'type': 'Fill in the Blank',
                        'question': question.question,
                        'correct_answer': question.answer
                    })
            return True
        except Exception as e:
            st.error(f"Error: {e}")
            return False

    def attempt_quiz(self):
        for i, q in enumerate(self.questions):
            st.markdown(f"### Question {i+1} : {q['question']}")

            if q['type'] == 'MCQ':
                st.session_state.user_answers[i] = st.radio(
                    f"Select answer for Question {i+1}",
                    q['options'],
                    key=f"mcq_{i}"
                )

            else:
                st.session_state.user_answers[i] = st.text_input(
                    f"Fill in the blank for Question {i+1}",
                    key=f"fill_blank_{i}"
                )

    def evaluate_quiz(self):
        results = []

        for i, q in enumerate(st.session_state.questions):
            user_ans = st.session_state.user_answers.get(i, "")
            if q['type'] == 'MCQ':
                is_correct = user_ans == q['correct_answer']
            else:
                is_correct = user_ans.strip().lower() == q['correct_answer'].strip().lower()

            results.append({
                'question_number': i + 1,
                'question': q['question'],
                'user_answer': user_ans,
                'correct_answer': q['correct_answer'],
                'is_correct': is_correct
            })

        st.session_state.results = results

    def generate_result_dataframe(self):
        return pd.DataFrame(self.results)

    def save_to_csv(self, filename_prefix="quiz_results"):
        if not self.results:
            return None

        df = self.generate_result_dataframe()

        from datetime import datetime
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"{filename_prefix}_{timestamp}.csv"

        os.makedirs('results', exist_ok=True)
        path = os.path.join('results', filename)

        try:
            df.to_csv(path, index=False)
            st.success(f"Results saved at {path}")
            return path
        except Exception as e:
            st.error(f"Failed to save results at {path}: {str(e)}")
            return None

