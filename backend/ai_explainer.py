import os
import openai
from dotenv import load_dotenv

load_dotenv()

openai.api_key = os.getenv("OPENAI_API_KEY")

def generate_explanation(question, user_answer, correct_answer, level="simple"):
    if not openai.api_key:
        return f"Explanation for '{question}': The correct answer is {correct_answer}. (OpenAI API Key not set)"

    prompt = f"""
    A student answered a quiz question incorrectly.
    Question: {question}
    Student's Answer: {user_answer}
    Correct Answer: {correct_answer}
    
    Provide a {level} explanation of why the correct answer is right and why the student's answer might be wrong.
    If 'simple', explain like the student is 10 years old.
    If 'advanced', provide a detailed technical explanation.
    """

    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error generating explanation: {str(e)}"
