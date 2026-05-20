import streamlit as st


st.set_page_config(
    page_title="AI 앱 개발 실습",
    page_icon="🤖",
    layout="centered",
)

st.title("AI 앱 개발 실습")
st.write("Streamlit으로 만든 간단한 실습 예제입니다.")

name = st.text_input("이름을 입력하세요", placeholder="예: 김학생")
interest = st.selectbox(
    "관심 있는 AI 주제를 선택하세요",
    ["프롬프트 엔지니어링", "코드 생성", "데이터 분석", "챗봇 개발"],
)
level = st.slider("현재 이해도", min_value=1, max_value=5, value=3)

if st.button("결과 보기"):
    display_name = name.strip() or "학습자"
    st.success(f"{display_name}님, '{interest}' 주제로 실습을 시작합니다.")
    st.info(f"현재 이해도는 {level}/5 입니다.")

st.divider()
st.subheader("실행 방법")
st.code("streamlit run app.py", language="bash")
