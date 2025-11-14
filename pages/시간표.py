import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
from datetime import datetime
import numpy as np

# 페이지 설정
st.set_page_config(page_title="초등학교 6학년 시간표", layout="wide")
st.title("📚 초등학교 6학년 시간표 시각화")

# 시간표 데이터 생성
schedule_data = {
    "시간": ["08:00-08:40", "08:40-09:20", "09:20-10:00", "10:00-10:20", 
             "10:20-11:00", "11:00-11:40", "11:40-12:20", "12:20-13:00", 
             "13:00-13:40", "13:40-14:20", "14:20-14:30"],
    "월": ["국어", "국어", "수학", "쉬는시간", "수학", "사회", "과학", "점심시간", "미술", "음악", "청소"],
    "화": ["영어", "수학", "과학", "쉬는시간", "국어", "수학", "체육", "점심시간", "컴퓨터", "동아리", "청소"],
    "수": ["국어", "수학", "영어", "쉬는시간", "사회", "미술", "과학", "점심시간", "체육", "음악", "청소"],
    "목": ["수학", "국어", "사회", "쉬는시간", "과학", "영어", "음악", "점심시간", "체육", "컴퓨터", "청소"],
    "금": ["국어", "과학", "미술", "쉬는시간", "영어", "음악", "체육", "점심시간", "동아리", "컴퓨터", "청소"],
}

df_schedule = pd.DataFrame(schedule_data)

# 탭 생성
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📋 표 형식", "🎨 히트맵", "📊 과목별 분포", "🎪 대시보드", "📈 인터랙티브"])

# TAB 1: 표 형식
with tab1:
    st.subheader("시간표 (표 형식)")
    st.dataframe(df_schedule, use_container_width=True)
    
    # CSV 다운로드
    csv = df_schedule.to_csv(index=False).encode('utf-8-sig')
    st.download_button(
        label="📥 CSV로 다운로드",
        data=csv,
        file_name="초등6학년_시간표.csv",
        mime="text/csv"
    )

# TAB 2: 히트맵 시각화
with tab2:
    st.subheader("시간표 히트맵")
    
    # 과목별 색상 매핑
    subject_colors = {
        "국어": 1, "수학": 2, "영어": 3, "사회": 4, "과학": 5,
        "미술": 6, "음악": 7, "체육": 8, "컴퓨터": 9, "동아리": 10,
        "쉬는시간": 0, "점심시간": 0, "청소": 0
    }
    
    # 데이터 변환
    heatmap_data = df_schedule.set_index("시간")[["월", "화", "수", "목", "금"]].applymap(
        lambda x: subject_colors.get(x, 0)
    )
    
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(heatmap_data, annot=df_schedule.set_index("시간")[["월", "화", "수", "목", "금"]], 
                fmt="", cmap="Set3", cbar=False, ax=ax, linewidths=2, linecolor='white')
    ax.set_title("시간표 히트맵", fontsize=16, fontweight='bold', pad=20)
    ax.set_ylabel("수업 시간", fontsize=12)
    ax.set_xlabel("요일", fontsize=12)
    plt.tight_layout()
    st.pyplot(fig)

# TAB 3: 과목별 분포
with tab3:
    st.subheader("과목별 수업 시간 분포")
    
    # 과목별 수업 시간 계산
    all_subjects = []
    for col in ["월", "화", "수", "목", "금"]:
        all_subjects.extend(df_schedule[col].tolist())
    
    # 쉬는시간, 점심시간, 청소 제외
    filtered_subjects = [s for s in all_subjects if s not in ["쉬는시간", "점심시간", "청소"]]
    subject_counts = pd.Series(filtered_subjects).value_counts().sort_values(ascending=False)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**과목별 수업 횟수**")
        fig, ax = plt.subplots(figsize=(10, 6))
        colors = plt.cm.Set3(np.linspace(0, 1, len(subject_counts)))
        ax.barh(subject_counts.index, subject_counts.values, color=colors)
        ax.set_xlabel("수업 횟수 (주간)", fontsize=11)
        ax.set_title("과목별 주간 수업 횟수", fontsize=13, fontweight='bold')
        ax.grid(axis='x', alpha=0.3)
        for i, v in enumerate(subject_counts.values):
            ax.text(v, i, f" {int(v)}", va='center')
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.write("**과목별 분포 (원형 그래프)**")
        fig, ax = plt.subplots(figsize=(8, 8))
        colors = plt.cm.Set3(np.linspace(0, 1, len(subject_counts)))
        wedges, texts, autotexts = ax.pie(subject_counts.values, labels=subject_counts.index, 
                                            autopct='%1.1f%%', colors=colors, startangle=90)
        ax.set_title("주간 과목 비율", fontsize=13, fontweight='bold', pad=20)
        for autotext in autotexts:
            autotext.set_color('black')
            autotext.set_fontweight('bold')
        plt.tight_layout()
        st.pyplot(fig)

# TAB 4: 대시보드
with tab4:
    st.subheader("🎯 시간표 분석 대시보드")
    
    col1, col2, col3, col4 = st.columns(4)
    
    # 주간 수업 시수
    total_classes = len(df_schedule) - 3  # 쉬는시간, 점심시간, 청소 제외
    col1.metric("주간 총 수업 시수", f"{total_classes} 시간", "+5 과목")
    
    # 점심시간
    col2.metric("점심시간", "60분", "매일")
    
    # 체육 수업
    phys_ed_count = sum([list(df_schedule[day]).count("체육") for day in ["월", "화", "수", "목", "금"]])
    col3.metric("체육 수업", f"주 {phys_ed_count}회")
    
    # 특별 활동
    special_count = sum([list(df_schedule[day]).count("동아리") for day in ["월", "화", "수", "목", "금"]])
    col4.metric("동아리 활동", f"주 {special_count}회")
    
    st.divider()
    
    # 요일별 분석
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**요일별 수업 구성**")
        subject_by_day = {}
        for day in ["월", "화", "수", "목", "금"]:
            subjects = [s for s in df_schedule[day] if s not in ["쉬는시간", "점심시간", "청소"]]
            subject_by_day[day] = len(subjects)
        
        fig, ax = plt.subplots(figsize=(8, 5))
        days = list(subject_by_day.keys())
        counts = list(subject_by_day.values())
        bars = ax.bar(days, counts, color=['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8'])
        ax.set_ylabel("수업 시간 개수", fontsize=11)
        ax.set_title("요일별 수업 시간 분포", fontsize=13, fontweight='bold')
        ax.set_ylim([0, max(counts) + 1])
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom', fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.write("**시간대별 활동 분석**")
        time_activity = {}
        for idx, time in enumerate(df_schedule["시간"]):
            if "쉬는시간" in df_schedule.iloc[idx, 1:].values:
                time_activity[time] = "쉬는시간"
            elif "점심시간" in df_schedule.iloc[idx, 1:].values:
                time_activity[time] = "점심시간"
            elif "청소" in df_schedule.iloc[idx, 1:].values:
                time_activity[time] = "청소"
            else:
                time_activity[time] = "수업"
        
        activity_counts = pd.Series(time_activity).value_counts()
        fig, ax = plt.subplots(figsize=(8, 5))
        colors_activity = ['#4ECDC4', '#FFE66D', '#95E1D3', '#C7CEEA']
        bars = ax.bar(activity_counts.index, activity_counts.values, 
                     color=colors_activity[:len(activity_counts)])
        ax.set_ylabel("시간 블록 개수", fontsize=11)
        ax.set_title("활동 유형별 시간 분배", fontsize=13, fontweight='bold')
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}', ha='center', va='bottom', fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig)

# TAB 5: 인터랙티브 시각화
with tab5:
    st.subheader("🔄 인터랙티브 시간표 (Plotly)")
    
    # 데이터 준비
    schedule_long = []
    for idx, row in df_schedule.iterrows():
        for day in ["월", "화", "수", "목", "금"]:
            schedule_long.append({
                "시간": row["시간"],
                "요일": day,
                "과목": row[day]
            })
    
    df_long = pd.DataFrame(schedule_long)
    
    # Plotly 히트맵
    subject_list = df_long["과목"].unique()
    color_map = {subject: i for i, subject in enumerate(subject_list)}
    df_long["color_code"] = df_long["과목"].map(color_map)
    
    fig = px.density_heatmap(
        df_long, 
        x="요일", 
        y="시간",
        nbinsx=5,
        nbinsy=11,
        title="시간표 인터랙티브 히트맵",
        hover_data={"과목": True}
    )
    fig.update_layout(height=600, xaxis_title="요일", yaxis_title="시간")
    st.plotly_chart(fig, use_container_width=True)
    
    # 과목별 선택 필터
    st.write("**특정 과목 찾기**")
    selected_subject = st.selectbox("과목을 선택하세요:", sorted(df_long["과목"].unique()))
    
    subject_schedule = df_long[df_long["과목"] == selected_subject]
    
    fig = px.scatter(
        subject_schedule,
        x="요일",
        y="시간",
        size_max=400,
        color_discrete_sequence=['#FF6B6B'],
        title=f"'{selected_subject}' 수업 시간표"
    )
    fig.update_traces(marker=dict(size=15))
    st.plotly_chart(fig, use_container_width=True)
    
    if len(subject_schedule) > 0:
        st.info(f"✏️ {selected_subject}은(는) 주간 {len(subject_schedule)}회 수업이 있습니다.")
        st.write("**수업 시간:**")
        st.write(subject_schedule[["요일", "시간"]].to_string(index=False))

st.divider()
st.markdown("---")
st.write("💡 **팁**: 각 탭을 클릭하여 다양한 시각화 방법을 살펴보세요!")
