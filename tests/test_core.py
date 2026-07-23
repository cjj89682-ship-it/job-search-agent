import tempfile
import unittest
from pathlib import Path

from core import analyze_job, draft_hr_replies
from storage import InterviewStore


class JobAnalysisTests(unittest.TestCase):
    def test_job_match_and_fields(self):
        jd = """
公司：示例科技
岗位：AI应用开发工程师
薪资：15-25K
工作地点：深圳
要求：熟悉 Python、RAG、FastAPI、Docker，了解大模型和向量数据库。
"""
        resume = "使用 Python 和 FastAPI 开发智能体，学习过 RAG 与大模型。"
        result = analyze_job(jd, resume)
        self.assertEqual(result.company, "示例科技")
        self.assertEqual(result.position, "AI应用开发工程师")
        self.assertIn("Python", result.matched_skills)
        self.assertIn("Docker", result.missing_skills)
        self.assertGreater(result.match_score, 50)

    def test_empty_job_is_rejected(self):
        with self.assertRaises(ValueError):
            analyze_job("", "Python")

    def test_hr_schedule_replies(self):
        replies = draft_hr_replies("明天下午方便面试吗？")
        self.assertEqual(len(replies), 3)
        self.assertTrue(any("时间" in reply for reply in replies))


class StorageTests(unittest.TestCase):
    def test_save_and_update(self):
        with tempfile.TemporaryDirectory() as directory:
            store = InterviewStore(Path(directory) / "test.db")
            record_id = store.save(
                {
                    "company": "示例科技",
                    "position": "AI开发",
                    "match_score": 80,
                    "required_skills": ["Python"],
                }
            )
            self.assertEqual(record_id, 1)
            self.assertEqual(store.list_all()[0]["status"], "待沟通")
            store.update_status(record_id, "一面")
            self.assertEqual(store.list_all()[0]["status"], "一面")


if __name__ == "__main__":
    unittest.main()
