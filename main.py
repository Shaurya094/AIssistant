from groq import generate_response

import re 
import streamlit as st

def looks_incomplete(text: str) -> bool:
    if not text or len(text.strip()) < 10:
        return True
    t = text.strip()
    if t.endswith(("**", "*", "-", "--", ":", ",", "(", "[", "{")):
        return True
    if re.search(r"\d+\.\s*\*\$", t):
        return True
    if not re.search(r"[.!?]\s*$", t):
        return True
    return False

def complete_answer(question: str, max_rounds: int = 2)-> str:
    base_prompt = (
        "Answer clearly in numbered points." \
        "Do not cut sentences. Finish each sentence fully.\n\n"
        f"Question: {question}"
    )

    ans = generate_response(base_prompt, temperature=0.3, max_tokens=1024)
    rounds = 0
    while rounds < max_rounds and looks_incomplete(ans):
        cont_prompt = (
            "Continue EXACTLY from where you stopped."
            "Do NOT repeat earlier text."
            "Finish the incomplete point and complete the answer."
            f"Question: {question}\n\n"
            f"Answer so far: {ans}\n\n Continue:"
        )
        more = generate_response(cont_prompt, temperature=0.3, max_tokens=1024)
        if not more or more.strip() in ans:
            break
        ans = (ans.rstrip() + "\n" + more.lstrip()).strip()
        rounds += 1

    return ans

def main():
    st.title("AI Teaching Assistant")
    st.write("Ask me anything!")
    user = st.text_input("Enter your question...\n >")

    if user:
        st.write(f"**Your question:** {user}")
        response = complete_answer(user)
        st.write("**AI's answer:**")
        st.markdown(response)
    else:
        st.info("Please enter a question to ask.")

if __name__ == "__main__":
    main()