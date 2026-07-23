from __future__ import annotations

import csv
import io

import streamlit as st

from core import analyze_job, draft_hr_replies
from storage import InterviewStore


st.set_page_config(page_title="AI求职对接助手", page_icon="🧭", layout="wide")
store = InterviewStore()

if "analysis" not in st.session_state:
    st.session_state.analysis = None

st.title("AI求职对接助手")
st.caption("岗位对标 · 面试表自动填充 · HR沟通辅助｜发送前始终由本人确认")

tab_analyze, tab_reply, tab_tracker = st.tabs(
    ["岗位对标与面试表", "HR回复助手", "求职进度"]
)

with tab_analyze:
    left, right = st.columns([1, 1])
    with left:
        st.subheader("1. 输入岗位和个人信息")
        source_url = st.text_input("岗位链接（选填）")
        job_text = st.text_area(
            "岗位信息",
            height=320,
            placeholder="复制前程无忧职位页面中的公司、岗位、薪资、职位描述和任职要求……",
        )
        resume_text = st.text_area(
            "你的简历/项目经历",
            height=260,
            placeholder="粘贴简历内容。系统只根据你提供的真实经历进行匹配，不会虚构。",
        )
        if st.button("开始岗位对标", type="primary", use_container_width=True):
            try:
                st.session_state.analysis = analyze_job(job_text, resume_text).to_dict()
                st.success("分析完成，请在右侧检查并修改面试表。")
            except ValueError as error:
                st.error(str(error))

    with right:
        st.subheader("2. 检查并修改面试表")
        analysis = st.session_state.analysis
        if not analysis:
            st.info("提交岗位信息后，这里会自动生成可编辑的面试表。")
        else:
            score = analysis["match_score"]
            st.metric("岗位技能匹配度", f"{score}%")
            st.progress(score / 100)
            with st.form("interview_form"):
                col1, col2 = st.columns(2)
                company = col1.text_input("公司", analysis["company"])
                position = col2.text_input("岗位", analysis["position"])
                salary = col1.text_input("薪资", analysis["salary"])
                location = col2.text_input("地点", analysis["location"])
                recruiter = col1.text_input("HR/联系人")
                interview_time = col2.text_input("面试时间")
                status = st.selectbox(
                    "当前状态",
                    ["待沟通", "已沟通", "已投递", "笔试", "一面", "二面", "Offer", "结束"],
                )
                jd_summary = st.text_area("岗位摘要", analysis["jd_summary"])
                required = st.text_input(
                    "岗位技能要求", "、".join(analysis["required_skills"])
                )
                missing = st.text_input(
                    "需要补强", "、".join(analysis["missing_skills"])
                )
                opening = st.text_area("给HR的开场白", analysis["opening_message"])
                questions = st.text_area(
                    "预测面试题", "\n".join(analysis["interview_questions"]), height=150
                )
                plan = st.text_area(
                    "面试准备计划", "\n".join(analysis["preparation_plan"]), height=150
                )
                notes = st.text_area("个人备注")
                submitted = st.form_submit_button(
                    "确认并保存面试表", type="primary", use_container_width=True
                )
                if submitted:
                    record_id = store.save(
                        {
                            "company": company,
                            "position": position,
                            "status": status,
                            "source_url": source_url,
                            "recruiter": recruiter,
                            "interview_time": interview_time,
                            "salary": salary,
                            "location": location,
                            "match_score": score,
                            "jd_summary": jd_summary,
                            "required_skills": [x for x in required.split("、") if x],
                            "missing_skills": [x for x in missing.split("、") if x],
                            "opening_message": opening,
                            "interview_questions": [
                                x for x in questions.splitlines() if x
                            ],
                            "preparation_plan": [x for x in plan.splitlines() if x],
                            "notes": notes,
                        }
                    )
                    st.success(f"已保存为第 {record_id} 条面试记录。")

with tab_reply:
    st.subheader("HR消息回复建议")
    st.warning("请核对薪资、时间、经历等事实后再发送。系统不会自动操作招聘平台。")
    hr_message = st.text_area("粘贴HR发来的消息", height=160)
    reply_profile = st.text_area("补充你的真实情况（选填）", height=100)
    if st.button("生成三种回复", use_container_width=True):
        try:
            for index, reply in enumerate(
                draft_hr_replies(hr_message, reply_profile), start=1
            ):
                st.text_area(f"方案 {index}", reply, key=f"reply_{index}")
        except ValueError as error:
            st.error(str(error))

with tab_tracker:
    st.subheader("求职进度")
    records = store.list_all()
    if not records:
        st.info("还没有记录，请先完成一次岗位对标并保存面试表。")
    else:
        display_fields = [
            "id",
            "company",
            "position",
            "status",
            "match_score",
            "interview_time",
            "salary",
            "location",
            "updated_at",
        ]
        st.dataframe(
            [{field: row[field] for field in display_fields} for row in records],
            use_container_width=True,
            hide_index=True,
        )
        ids = [row["id"] for row in records]
        selected_id = st.selectbox("选择记录编号", ids)
        new_status = st.selectbox(
            "更新状态",
            ["待沟通", "已沟通", "已投递", "笔试", "一面", "二面", "Offer", "结束"],
            key="tracker_status",
        )
        if st.button("保存状态"):
            store.update_status(selected_id, new_status)
            st.success("状态已更新，刷新页面后可查看。")

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=display_fields)
        writer.writeheader()
        for row in records:
            writer.writerow({field: row[field] for field in display_fields})
        st.download_button(
            "导出CSV",
            output.getvalue().encode("utf-8-sig"),
            file_name="求职进度.csv",
            mime="text/csv",
        )
