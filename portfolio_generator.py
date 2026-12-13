import re
from datetime import datetime
from typing import List, Optional


class Profile:
    """개인 기본 정보와 유효성 규칙을 책임지는 객체"""

    def __init__(self, name: str, bio: str, email: str):
        self._name = ""
        self._bio = ""
        self._email = ""
        self.update_profile(name, bio, email)

    def update_profile(self, name: str, bio: str, email: str) -> None:
        if not name or not name.strip():
            raise ValueError("이름은 비어 있을 수 없습니다.")
        if not bio or not bio.strip():
            raise ValueError("자기소개는 비어 있을 수 없습니다.")
        if not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email.strip()):
            raise ValueError(f"유효하지 않은 이메일 형식입니다: {email}")

        self._name = name.strip()
        self._bio = bio.strip()
        self._email = email.strip()

    @property
    def name(self) -> str:
        return self._name

    @property
    def bio(self) -> str:
        return self._bio

    @property
    def email(self) -> str:
        return self._email


class Skill:
    """개별 기술 스택 정보와 숙련도 규칙을 관리하는 객체"""

    VALID_LEVELS = ("초급", "중급", "상급")

    def __init__(self, name: str, category: str, level: str = "초급"):
        if not name or not name.strip():
            raise ValueError("기술 이름은 비어 있을 수 없습니다.")
        if not category or not category.strip():
            raise ValueError("기술 카테고리는 비어 있을 수 없습니다.")
        if level not in self.VALID_LEVELS:
            raise ValueError(f"숙련도는 {self.VALID_LEVELS} 중 하나여야 합니다.")

        self.name = name.strip()
        self.category = category.strip()
        self.level = level

    def to_html(self) -> str:
        return f"<li><strong>[{self.category}]</strong> {self.name} <span class='badge'>{self.level}</span></li>"


class Project:
    """프로젝트 항목의 정보, 날짜 규칙, 개별 HTML 표현을 책임지는 객체"""

    def __init__(
        self,
        title: str,
        start_date: str,
        end_date: str,
        description: str,
        tags: Optional[List[str]] = None,
    ):
        if not title or not title.strip():
            raise ValueError("프로젝트 제목은 필수입니다.")
        if not description or not description.strip():
            raise ValueError("프로젝트 설명은 필수입니다.")

        self._validate_dates(start_date, end_date)

        self.title = title.strip()
        self.start_date = start_date
        self.end_date = end_date
        self.description = description.strip()
        self._tags: List[str] = []

        if tags:
            for tag in tags:
                self.add_tag(tag)

    @staticmethod
    def _validate_dates(start_date: str, end_date: str) -> None:
        try:
            start = datetime.strptime(start_date, "%Y-%m")
            end = datetime.strptime(end_date, "%Y-%m")
        except ValueError as e:
            raise ValueError("날짜는 'YYYY-MM' 형식이어야 합니다.") from e

        if end < start:
            raise ValueError(f"종료일({end_date})이 시작일({start_date})보다 빠를 수 없습니다.")

    def add_tag(self, tag: str) -> None:
        cleaned = tag.strip()
        if cleaned and cleaned not in self._tags:
            self._tags.append(cleaned)

    @property
    def tags(self) -> List[str]:
        return list(self._tags)

    def to_html(self) -> str:
        tags_html = " ".join(f"<span class='tag'>#{t}</span>" for t in self._tags)
        return f"""
        <div class="project-card">
            <div class="project-header">
                <h3>{self.title}</h3>
                <span class="period">{self.start_date} ~ {self.end_date}</span>
            </div>
            <p>{self.description}</p>
            <div class="tags">{tags_html}</div>
        </div>
        """


class PortfolioManager:
    """포트폴리오 전체 콘텐츠 컬렉션과 중복 방지·조회 규칙을 관리하는 객체"""

    def __init__(self, profile: Profile):
        self.profile = profile
        self._skills: List[Skill] = []
        self._projects: List[Project] = []

    def add_skill(self, skill: Skill) -> None:
        if any(s.name.lower() == skill.name.lower() for s in self._skills):
            raise ValueError(f"이미 등록된 기술 스택입니다: {skill.name}")
        self._skills.append(skill)

    def add_project(self, project: Project) -> None:
        if any(p.title.lower() == project.title.lower() for p in self._projects):
            raise ValueError(f"이미 등록된 프로젝트 제목입니다: {project.title}")
        self._projects.append(project)

    def get_projects_by_tag(self, tag: str) -> List[Project]:
        if not tag or not tag.strip():
            return list(self._projects)
        target = tag.strip().lower()
        return [p for p in self._projects if any(t.lower() == target for t in p.tags)]

    @property
    def skills(self) -> List[Skill]:
        return list(self._skills)

    @property
    def projects(self) -> List[Project]:
        return list(self._projects)


class HtmlRenderer:
    """검증된 포트폴리오 데이터를 HTML 문서로 변환·저장하는 책임을 가진 객체"""

    def render(self, manager: PortfolioManager) -> str:
        skills_html = "\n            ".join(s.to_html() for s in manager.skills)
        projects_html = "\n        ".join(p.to_html() for p in manager.projects)

        if not projects_html:
            projects_html = "<p class='empty'>등록된 프로젝트가 없습니다.</p>"

        return f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{manager.profile.name}의 포트폴리오</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, sans-serif; line-height: 1.6; max-width: 800px; margin: 40px auto; padding: 0 20px; color: #24292f; }}
        h1 {{ border-bottom: 2px solid #0969da; padding-bottom: 10px; color: #0969da; }}
        section {{ margin-top: 32px; }}
        h2 {{ font-size: 1.25rem; color: #1f2328; border-left: 4px solid #0969da; padding-left: 10px; }}
        ul {{ padding-left: 20px; }}
        li {{ margin-bottom: 6px; }}
        .badge {{ background: #ddf4ff; color: #0969da; font-size: 0.8rem; padding: 2px 8px; border-radius: 12px; margin-left: 6px; }}
        .project-card {{ border: 1px solid #d0d7de; border-radius: 8px; padding: 16px; margin-bottom: 16px; background: #f6f8fa; }}
        .project-header {{ display: flex; justify-content: space-between; align-items: center; }}
        .project-header h3 {{ margin: 0; color: #0969da; }}
        .period {{ font-size: 0.85rem; color: #57606a; }}
        .tag {{ display: inline-block; background: #eaeef2; color: #24292f; font-size: 0.8rem; padding: 2px 8px; border-radius: 6px; margin-right: 6px; }}
    </style>
</head>
<body>
    <h1>{manager.profile.name}의 포트폴리오</h1>
    <section>
        <h2>👨‍💻 자기소개</h2>
        <p>{manager.profile.bio}</p>
    </section>
    <section>
        <h2>🛠️ 기술 스택</h2>
        <ul>
            {skills_html}
        </ul>
    </section>
    <section>
        <h2>🚀 프로젝트</h2>
        {projects_html}
    </section>
    <section>
        <h2>📬 연락처</h2>
        <p>Email: <a href="mailto:{manager.profile.email}">{manager.profile.email}</a></p>
    </section>
</body>
</html>
"""

    def save_to_file(self, manager: PortfolioManager, filepath: str = "index.html") -> None:
        html_content = self.render(manager)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)


def main():
    # 1. 기존 1차 포트폴리오 기반 프로필 생성
    profile = Profile(
        name="윤수현",
        bio="안녕하세요! 열정적인 초보 개발자 윤수현입니다.",
        email="soohyun0335@hufs.ac.kr",
    )
    portfolio = PortfolioManager(profile)

    # 2. 기술 스택 등록 (기존 항목 + 숙련도/카테고리 구조화)
    portfolio.add_skill(Skill("HTML5 / CSS3 / JavaScript", "Frontend", "중급"))
    portfolio.add_skill(Skill("Git & GitHub", "Collaboration", "중급"))
    portfolio.add_skill(Skill("Python", "Backend / Scripting", "중급"))
    portfolio.add_skill(Skill("C++", "Programming", "초급"))

    # 3. 프로젝트 이력 추가 (객체 추가로 HTML 자동 확장)
    portfolio.add_project(
        Project(
            title="개인 포트폴리오 웹페이지 구축",
            start_date="2026-11",
            end_date="2026-12",
            description="GitHub Pages를 활용한 정적 포트폴리오 제작 및 Python 객체지향 생성기로 리팩터링",
            tags=["HTML", "CSS", "Python", "OOP"],
        )
    )

    # 4. HTML 파일 생성
    renderer = HtmlRenderer()
    renderer.save_to_file(portfolio, "index.html")
    print("[성공] index.html 파일이 정상적으로 생성되었습니다.")


if __name__ == "__main__":
    main()