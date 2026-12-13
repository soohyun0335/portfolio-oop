import unittest
from portfolio_generator import Profile, Skill, Project, PortfolioManager, HtmlRenderer


class TestPortfolioOOP(unittest.TestCase):
    def setUp(self):
        self.profile = Profile("윤수현", "열정적인 초보 개발자입니다.", "soohyun0335@hufs.ac.kr")
        self.manager = PortfolioManager(self.profile)

    def test_normal_flow_and_html_generation(self):
        """[정상 동작] 유효한 기술 및 프로젝트 등록 후 HTML에 반영되는지 확인"""
        self.manager.add_skill(Skill("Python", "Language", "중급"))
        self.manager.add_project(
            Project("객체지향 생성기", "2026-11", "2026-12", "포트폴리오 자동 생성", ["Python", "OOP"])
        )
        html = HtmlRenderer().render(self.manager)
        self.assertIn("윤수현의 포트폴리오", html)
        self.assertIn("객체지향 생성기", html)
        self.assertIn("#Python", html)

    def test_exception_invalid_date_order(self):
        """[경계·예외] 프로젝트 종료일이 시작일보다 빠르면 거부하는지 확인"""
        with self.assertRaises(ValueError):
            Project("잘못된 프로젝트", "2026-12", "2026-10", "날짜 역전 테스트")

    def test_exception_empty_title_or_invalid_email(self):
        """[경계·예외] 빈 프로젝트 제목이나 잘못된 이메일 형식을 거부하는지 확인"""
        with self.assertRaises(ValueError):
            Project("   ", "2026-11", "2026-12", "제목 공백 테스트")
        with self.assertRaises(ValueError):
            Profile("윤수현", "소개", "invalid-email-format")

    def test_state_preservation_on_failed_update(self):
        """[상태 유지] 잘못된 수정/중복 등록 요청이 거부된 후 기존 상태가 유지되는지 확인"""
        self.manager.add_skill(Skill("Python", "Language", "중급"))
        with self.assertRaises(ValueError):
            self.manager.add_skill(Skill("python", "Language", "상급"))
        self.assertEqual(len(self.manager.skills), 1)
        self.assertEqual(self.manager.skills[0].level, "중급")

        with self.assertRaises(ValueError):
            self.profile.update_profile("", "새 소개", "wrong_email")
        self.assertEqual(self.profile.name, "윤수현")
        self.assertEqual(self.profile.email, "soohyun0335@hufs.ac.kr")

    def test_tag_filtering_and_original_list_immutability(self):
        """[확장·상태 유지] 태그 필터링 후에도 원본 목록이 손상되지 않는지 확인"""
        p1 = Project("웹 프로젝트", "2026-10", "2026-11", "설명1", ["HTML", "CSS"])
        p2 = Project("파이썬 툴", "2026-11", "2026-12", "설명2", ["Python"])
        self.manager.add_project(p1)
        self.manager.add_project(p2)

        filtered = self.manager.get_projects_by_tag("Python")
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0].title, "파이썬 툴")
        self.assertEqual(len(self.manager.projects), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)