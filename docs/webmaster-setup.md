# 검색엔진 등록 준비 — Google Search Console · Bing Webmaster Tools · IndexNow

PRINTONE 공식 사이트: **https://printone-studio.github.io/**
저장소: `printone-studio/printone-studio.github.io` (GitHub Pages, main 브랜치 루트 배포)

> 이 문서는 배포에 영향을 주지 않는 안내 문서입니다. 인증 토큰은 아직 없으므로 **가짜 verification 메타 태그를 넣지 않았습니다.** 아래 순서대로 소유권 확인을 받은 뒤 실제 토큰만 넣어 주세요.

---

## 1. 제출할 URL

| 항목 | URL |
| --- | --- |
| 사이트 | https://printone-studio.github.io/ |
| sitemap | https://printone-studio.github.io/sitemap.xml |
| robots.txt | https://printone-studio.github.io/robots.txt |

sitemap 에는 현재 10개 URL(홈, `course.html`, `/profile/`, `/en/profile/`, `/services/`, `/en/services/`, `/journal/`, 저널 기사 3편)이 들어 있고, 새 기사가 발행되면 자동으로 갱신됩니다.

---

## 2. Google Search Console (GSC)

1. https://search.google.com/search-console → **속성 추가** → **URL 접두어** 방식으로 `https://printone-studio.github.io/` 입력.
2. 소유권 확인 방법은 **HTML 태그**를 추천합니다.
   - GSC가 보여 주는 `<meta name="google-site-verification" content="…">` 한 줄을 복사해 `index.html` 의 `<head>` 안, `<meta name="robots" …>` 바로 아래에 붙이고 커밋·푸시합니다.
   - (대안) **HTML 파일 업로드**: GSC가 주는 `googleXXXXXXXX.html` 파일을 저장소 루트에 그대로 추가하고 커밋·푸시합니다.
3. 확인이 끝나면 **Sitemaps** 메뉴에 `sitemap.xml` 을 제출합니다.
4. **URL 검사**에 아래 페이지를 하나씩 넣어 **색인 생성 요청**을 누릅니다.
   - `https://printone-studio.github.io/`
   - `https://printone-studio.github.io/profile/`
   - `https://printone-studio.github.io/en/profile/`
   - `https://printone-studio.github.io/services/`
   - `https://printone-studio.github.io/en/services/`
   - `https://printone-studio.github.io/journal/`
   - `https://printone-studio.github.io/course.html`

## 3. Bing Webmaster Tools (BWT)

1. https://www.bing.com/webmasters → **Add site** → `https://printone-studio.github.io/`.
2. 가장 빠른 방법: **Import from Google Search Console** 로 GSC에서 사이트와 sitemap을 그대로 가져옵니다. (GSC 소유권 확인이 먼저 끝나 있어야 합니다.)
3. 직접 추가할 경우: 소유권 확인에서 **HTML Meta Tag** 또는 **XML 파일** 방식을 쓰고, sitemap은 `https://printone-studio.github.io/sitemap.xml` 을 제출합니다.
4. **URL Submission** 에서 주요 페이지 7개를 제출해 두면 색인이 빨라집니다.

## 4. (선택) 네이버 서치어드바이저

1. https://searchadvisor.naver.com → 사이트 등록 → `https://printone-studio.github.io/`.
2. 소유권 확인(HTML 태그 또는 파일) 후 **요청 → 사이트맵 제출** 에 `sitemap.xml` 을 넣고, **웹페이지 수집**에서 주요 URL을 요청합니다.

## 5. (선택) IndexNow — Bing·Naver 등 즉시 색인 알림

Bing Webmaster Tools에서 IndexNow를 켜면 Bing이 발급한 키를 **저장소 루트에 키 파일**(`<키>.txt`)로 두면 됩니다. Naver도 IndexNow를 지원합니다.

- **하지 말 것**: 가짜 키 파일을 미리 만들지 않습니다. BWT에서 실제 키를 받은 뒤에만 추가하세요.
- 키 파일 이름 예: `https://printone-studio.github.io/<발급된 키>.txt` → 파일 내용도 `<발급된 키>` 한 줄.
- 새 글 발행 후 알림 예시 (키를 받은 뒤에만 실행):
  ```bash
  curl -s "https://api.indexnow.org/indexnow?url=https://printone-studio.github.io/journal/<slug>/&key=<발급된 키>&keyLocation=https://printone-studio.github.io/<발급된 키>.txt"
  ```

---

## 배포 후 사용자 3줄 체크리스트

1. **GSC**: `https://search.google.com/search-console` → 속성 `https://printone-studio.github.io/` → HTML 태그(또는 HTML 파일)로 소유권 확인 → 토큰을 `index.html` `<head>`에 붙여 커밋(또는 파일 추가).
2. **GSC Sitemaps**: `sitemap.xml` 제출 → URL 검사로 홈·프로필·서비스·저널·기사 3편 색인 요청.
3. **Bing WMT**: `https://www.bing.com/webmasters` → **Import from Google Search Console** 로 그대로 가져오기 → URL Submission에 주요 페이지 제출.

---

## 참고 — 이미 적용된 SEO/GEO 설정

- `robots.txt`: 전체 허용 + Googlebot·Bingbot·OAI-SearchBot·GPTBot·PerplexityBot·ClaudeBot 등 검색·AI 크롤러 명시 허용 + Sitemap.
- 모든 페이지 `<head>`: `canonical`, `hreflang`(ko/en/x-default, 번역이 있는 쌍만 en 추가), Open Graph, Twitter Card, `robots: index,follow,max-image-preview:large`.
- JSON-LD: `Organization`, `Person`, `ProfessionalService`, `OfferCatalog`, `Course`, `Article`, `Blog`, `ProfilePage`, `CollectionPage`, `FAQPage`, `BreadcrumbList`.
- 모든 본문·헤딩·메타·JSON-LD는 JavaScript 없이 정적 HTML로 제공됩니다.
