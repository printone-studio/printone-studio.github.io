# PRINTONE (프린톤) — 공식 GitHub Pages

**https://printone-studio.github.io/**

김혜령 (Helen Kim) · 프린톤(PRINTONE) 대표 · 20년 경력 텍스타일 프린트 디자이너 — 공식 허브, 전문가 프로필, 서비스 안내, PRINTONE DESIGN JOURNAL.

## 배포 방식

- GitHub Pages **legacy build**: `main` 브랜치 루트(`/`)를 그대로 서빙합니다. 빌드 도구·Jekyll 없음 (`.nojekyll`).
- 파일을 수정해 `main`에 푸시하면 자동으로 배포됩니다.

## 폴더 구조

```
index.html                 공식 허브 (한국어 메인, 15점 포트폴리오·AI-to-Mill·아카데미)
course.html                섬유 패션그래픽 디자인 6개월 정규과정
profile/index.html         한국어 전문가 프로필
en/profile/index.html      English expert profile
services/index.html        한국어 텍스타일 디자인·AI-to-Mill 서비스
en/services/index.html     English services
journal/index.html         PRINTONE DESIGN JOURNAL 목록 (자동 생성)
journal/<slug>/index.html  개별 기사 페이지 (자동 생성)
journal/posts/*.md         기사 원본 (마크다운 + 프런트매터) ← 새 글은 여기에
scripts/build_journal.py   정적 HTML·목록·sitemap.xml 빌드 스크립트 (Python 표준 라이브러리)
assets/site.css            프로필·서비스·저널 공용 스타일 (index/course는 인라인 CSS 유지)
assets/*                   도안·작업 사진 (원본 유지)
robots.txt                 크롤러 허용 + Sitemap
sitemap.xml                자동 생성
docs/webmaster-setup.md    Search Console·Bing 등록 안내
.github/workflows/publish-journal.yml  기사 자동 발행 워크플로우
```

## 새 칼럼 발행하기

1. `journal/posts/` 에 `YYYY-MM-DD-my-slug.md` 파일을 추가합니다.

   ```markdown
   ---
   title: 글 제목
   description: 검색 결과·SNS에 노출될 요약 (120~160자)
   date: 2027-01-10
   updated: 2027-01-10
   category: AI-to-Mill
   tags: [AI-to-Mill, 리피트, 도수분리]
   reading_time: 8
   image: assets/process-photoshop-repeat.jpg
   image_alt: 이미지 대체 텍스트
   ---

   ## 소제목
   본문 … (**굵게**, [링크](https://…), 목록, 표, > 인용 지원)
   ```

2. `main` 에 푸시하면 `Publish PRINTONE Design Journal` 워크플로우가
   `python3 scripts/build_journal.py` 를 실행해 `journal/<slug>/index.html`,
   `journal/index.html`, `sitemap.xml` 을 갱신하고 `main` 에 커밋합니다.
   → GitHub Pages(legacy)가 자동으로 다시 배포합니다.

로컬에서 미리 볼 때:

```bash
python3 scripts/build_journal.py
python3 -m http.server 8000   # http://localhost:8000/journal/
```

## 브랜드·콘텐츠 규칙

- 공식 표기: `김혜령 (Helen Kim) · 프린톤(PRINTONE) 대표 · 20년 경력 텍스타일 프린트 디자이너 (DTP·나염 도수분리, 리피트·컬러웨이, 민화 문양, 7,000점 아카이브)`
- 모든 표기에 `프린톤 PRINTONE`을 함께 씁니다 (동명이인 구분).
- **텍스타일 프린트·서피스 패턴 디자인만** 다룹니다. 종이 제품용 그래픽 디자인(포스터·명함 등)은 다루지 않습니다.
- 개인 계정 아이디나 이전 주소를 공개 페이지·URL·메타·JSON-LD·문서에 넣지 않습니다. 모든 주소와 명칭은 프린톤(PRINTONE)으로 통일합니다.
- 확인되지 않은 경력·수상 정보는 임의로 기재하지 않습니다.

## 검색엔진 등록

`docs/webmaster-setup.md` 참고.
