# HANA MATCH · Streamlit

## 1. GitHub
새 저장소를 만들고 ZIP을 풀어 app.py, analysis_core.py, requirements.txt, README.md, .gitignore, .streamlit/config.toml을 저장소 루트에 업로드합니다. 비밀번호, 실제 응답, secrets.toml은 업로드하지 않습니다.

## 2. Supabase (실제 응답 운영에 필요)
https://supabase.com/dashboard 에서 새 프로젝트를 만듭니다. Connect에서 PostgreSQL Session pooler 연결 URI를 복사하고 DB 비밀번호를 설정합니다. URI 비밀번호에 특수문자가 있으면 URL 인코딩해야 합니다. 외부 접속에는 TLS를 사용합니다. 앱이 최초 연결 시 hana_responses, hana_meta 테이블을 생성합니다. Supabase SQL Editor에서 두 테이블의 RLS를 활성화하고 익명/인증 웹 API 권한을 철회하는 것이 좋습니다. SQL:

```sql
ALTER TABLE public.hana_responses ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.hana_meta ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON TABLE public.hana_responses, public.hana_meta FROM anon, authenticated;
```

전용 프로젝트를 사용하고 비밀번호를 공유하지 마세요. 데이터 보관 및 삭제 안내, 운영자 문의를 확정하고 접근 권한 및 실제 모바일 테스트를 마친 후 운영합니다. 백업 보관 정책도 확인하세요.

## 3. Streamlit
https://share.streamlit.io 에서 GitHub 계정으로 로그인 → Create app → 기존 repo 선택 → branch main → main file path `app.py`. Advanced settings > Secrets에 아래 예시를 실제 값으로 바꾸어 입력합니다. 프로젝트는 비밀 설정이 없으면 미리보기 모드로만 실행되며 응답을 저장하지 않습니다.

```toml
DATABASE_URL = "postgresql://.../postgres?sslmode=require"
ADMIN_KEY = "20자_이상의_충분히_긴_무작위_비밀번호"
RETENTION_NOTICE = "운영자가 정한 실제 보관 기간 및 삭제 절차"
CONTACT_NOTICE = "학교 측 지정 문의 창구"
```

Deploy를 누르면 생성된 HTTPS URL을 확인할 수 있습니다. 관리자 메뉴에서 비밀번호 입력 → 응답 마감 → 유효 응답 20개 이상에서 분석 및 공개 → CSV 추출. 결과는 개인 조회 코드로 확인하며 이름, 연락처, 상대 ID, 공통 조합 번호는 표시하지 않습니다. 응답 삭제 시 이미 공개한 결과는 비공개로 전환되어 재분석이 필요합니다. 보관 기한 종료 시 관리자 메뉴에서 전체 응답 삭제가 가능합니다. 조회 코드 분실은 복구할 수 없습니다. 익명 설문 특성상 중복 응답 차단을 보장하지 않습니다.

## 4. 로컬 확인
`pip install -r requirements.txt` 후 `streamlit run app.py`. 비밀 설정 없이 디자인과 예시 점수를 확인할 수 있습니다. 실제 운영 전 별도 테스트 DB로 제출/마감/공개/조회/삭제 및 모바일 UI를 검증하세요. 클라우드에서 SQLite/로컬 파일 저장은 보존을 보장하지 않으므로 사용하지 않습니다.

## 연구 해석
8개 이진 속성과 선호 응답, 양방향 조건 충족 점수, 탐욕적 익명 조합, 무작위 조합 500회 비교. 같은 지표로 최적화 및 평가하므로 실제 연애 성공률이나 실제 관계의 성과로 해석할 수 없습니다. 동일 참여자 반복 사용은 독립 표본이 아닙니다. 개인 식별 정보나 실제 만남 주선 기능이 없습니다.
