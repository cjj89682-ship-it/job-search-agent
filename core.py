from __future__ import annotations

import re
from dataclasses import asdict, dataclass


SKILL_ALIASES = {
    "Python": ("python",),
    "Java": ("java",),
    "C++": ("c++", "cpp"),
    "SQL": ("sql", "mysql", "postgresql"),
    "Git": ("git", "github"),
    "Linux": ("linux",),
    "FastAPI": ("fastapi",),
    "Django": ("django",),
    "Flask": ("flask",),
    "RAG": ("rag", "检索增强生成"),
    "Agent": ("agent", "智能体", "crewai", "langchain"),
    "Transformer": ("transformer",),
    "PyTorch": ("pytorch", "torch"),
    "TensorFlow": ("tensorflow",),
    "机器学习": ("机器学习", "machine learning"),
    "深度学习": ("深度学习", "deep learning"),
    "大模型": ("大模型", "llm", "large language model"),
    "YOLO": ("yolo", "目标检测"),
    "OpenCV": ("opencv",),
    "Docker": ("docker",),
    "Kubernetes": ("kubernetes", "k8s"),
    "向量数据库": ("向量数据库", "vector database", "milvus", "faiss", "chroma"),
}


@dataclass
class JobAnalysis:
    company: str
    position: str
    salary: str
    location: str
    required_skills: list[str]
    matched_skills: list[str]
    missing_skills: list[str]
    match_score: int
    jd_summary: str
    opening_message: str
    interview_questions: list[str]
    preparation_plan: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


def _first_match(patterns: list[str], text: str) -> str:
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            return match.group(1).strip(" ：:，,。")
    return ""


def _contains(text: str, aliases: tuple[str, ...]) -> bool:
    lowered = text.lower()
    return any(alias.lower() in lowered for alias in aliases)


def extract_skills(text: str) -> list[str]:
    return [name for name, aliases in SKILL_ALIASES.items() if _contains(text, aliases)]


def analyze_job(job_text: str, resume_text: str) -> JobAnalysis:
    if not job_text.strip():
        raise ValueError("岗位信息不能为空")

    company = _first_match(
        [r"(?:公司名称|公司)[:：]\s*([^\n]+)", r"招聘企业[:：]\s*([^\n]+)"], job_text
    )
    position = _first_match(
        [r"(?:职位名称|岗位名称|岗位|职位)[:：]\s*([^\n]+)"], job_text
    )
    salary = _first_match(
        [r"(?:薪资范围|薪资|月薪)[:：]\s*([^\n]+)", r"(\d+(?:\.\d+)?[-~—]\d+(?:\.\d+)?[Kk万][^\n]*)"],
        job_text,
    )
    location = _first_match(
        [r"(?:工作地点|地点|城市)[:：]\s*([^\n]+)"], job_text
    )

    required = extract_skills(job_text)
    resume_skills = set(extract_skills(resume_text))
    matched = [skill for skill in required if skill in resume_skills]
    missing = [skill for skill in required if skill not in resume_skills]
    score = round(len(matched) / len(required) * 100) if required else 50

    position_display = position or "该岗位"
    company_display = company or "贵公司"
    matched_display = "、".join(matched[:4]) or "相关项目开发"
    summary = (
        f"{position_display}重点要求"
        + ("、".join(required) if required else "岗位职责中描述的综合能力")
        + f"；当前技能匹配度约为 {score}%。"
    )
    opening = (
        f"您好，我对{company_display}的{position_display}很感兴趣。"
        f"我具备{matched_display}相关实践，并持续进行AI应用项目开发。"
        "请问该岗位目前还在招聘吗？如果方便，希望进一步了解团队的业务方向和岗位重点。"
    )

    questions = [
        f"请介绍一个与{matched[0] if matched else '该岗位'}相关的项目，以及你负责的部分。",
        f"你如何理解{position_display}的核心职责？",
        "项目出现效果不稳定或接口报错时，你通常如何定位问题？",
    ]
    questions.extend(f"你对{skill}的理解和实际使用经验是什么？" for skill in missing[:3])

    plan = [
        "准备1分钟和3分钟两个版本的自我介绍。",
        "使用背景、任务、行动、结果结构整理两个项目案例。",
        "逐条核对岗位要求，并为每一条准备事实证据。",
    ]
    plan.extend(f"补习并准备 {skill} 的基础概念和一个实践例子。" for skill in missing[:3])

    return JobAnalysis(
        company=company,
        position=position,
        salary=salary,
        location=location,
        required_skills=required,
        matched_skills=matched,
        missing_skills=missing,
        match_score=score,
        jd_summary=summary,
        opening_message=opening,
        interview_questions=questions,
        preparation_plan=plan,
    )


def draft_hr_replies(message: str, profile: str = "") -> list[str]:
    if not message.strip():
        raise ValueError("HR消息不能为空")

    lower = message.lower()
    if any(word in lower for word in ("时间", "几点", "面试安排", "方便面试")):
        return [
            "您好，感谢邀请。我可以参加面试，请问具体日期、时间和面试形式是什么？",
            "您好，感谢您的面试邀请。该时间我需要确认一下，稍后给您准确答复，可以吗？",
            "您好，感谢邀请。请问是否可以提供两个可选时间段，我确认后立即回复您？",
        ]
    if any(word in lower for word in ("薪资", "期望", "工资")):
        return [
            "您好，我会结合岗位职责、工作地点和整体薪酬结构综合考虑，希望先进一步了解岗位级别和薪资范围。",
            "您好，我目前更关注岗位匹配度和成长空间。请问该岗位的预算范围是多少？",
            "您好，我的期望可以在双方进一步沟通岗位职责后协商，也愿意参考贵公司的薪酬体系。",
        ]
    if any(word in lower for word in ("经验", "项目", "做过")):
        focus = "AI应用开发及相关项目" if not profile.strip() else profile.strip()[:60]
        return [
            f"您好，我有{focus}实践。方便的话，我可以进一步介绍项目背景、我负责的部分和最终结果。",
            "您好，我的经历与岗位部分要求匹配，也有正在补强的方向。我可以先发送针对该岗位整理的项目介绍。",
            "您好，我有相关实践，但会如实说明我的具体参与程度。请问您更关注哪一项能力？",
        ]
    return [
        "您好，感谢您的回复。我对该岗位很感兴趣，方便进一步沟通岗位职责和团队情况吗？",
        "您好，收到。请问接下来需要我补充简历、项目材料或可面试时间吗？",
        "您好，感谢联系。我希望进一步了解该岗位的主要工作内容、团队方向和招聘流程。",
    ]
