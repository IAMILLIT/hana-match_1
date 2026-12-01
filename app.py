import streamlit as st
import secrets, hashlib, json, csv, io
import psycopg
from psycopg.rows import dict_row
from analysis_core import QUESTIONS, eligible, analyze

st.set_page_config(page_title='HANA MATCH',page_icon='♡',layout='centered')
st.markdown('''<style>
.block-container{max-width:650px;padding-top:2rem;padding-bottom:2rem}
.stButton button,.stFormSubmitButton button{border-radius:14px;min-height:48px;font-weight:650;width:100%}
.hero{padding:25px 10px;text-align:center;background:linear-gradient(145deg,#362043,#20132d);border:1px solid #62405e;border-radius:22px;color:#fff6fc;margin-bottom:20px}
.hero small{color:#ff9dc6;letter-spacing:2px}.hero h1{font-size:2rem;line-height:1.4;margin:10px 0}.heart{color:#ff9dc6;font-size:66px;line-height:1.1}
.result{text-align:center;border:1px solid #62405e;border-radius:22px;padding:22px;color:#ff9dc6;background:#23172d;font-size:54px;font-weight:700}.result small{display:block;font-size:14px;color:#fff6fc}
</style>''',unsafe_allow_html=True)

def conf(k):
    try:return str(st.secrets.get(k,''))
    except (FileNotFoundError, KeyError):return ''
URL=conf('DATABASE_URL'); ADMIN=conf('ADMIN_KEY'); RETENTION=conf('RETENTION_NOTICE'); CONTACT=conf('CONTACT_NOTICE')
LIVE=bool(URL and len(ADMIN)>=20 and RETENTION and CONTACT)
def conn():return psycopg.connect(URL,row_factory=dict_row,connect_timeout=8)
def digest(t):return hashlib.sha256(t.encode()).hexdigest()
@st.cache_resource
def init(url):
    with conn() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS hana_responses(id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY, token text UNIQUE NOT NULL, own text NOT NULL, pref text NOT NULL, status text, score double precision, feedback integer, fun integer)''')
        c.execute('''CREATE TABLE IF NOT EXISTS hana_meta(k text PRIMARY KEY,v text NOT NULL)''')
        c.execute("INSERT INTO hana_meta VALUES('phase','open'),('benchmark','{}') ON CONFLICT DO NOTHING")
    return True

def phase(c,lock=False):return c.execute('SELECT v FROM hana_meta WHERE k=%s'+(' FOR UPDATE' if lock else ''),('phase',)).fetchone()['v']
def put(c,k,v):c.execute('UPDATE hana_meta SET v=%s WHERE k=%s',(v,k))
def bench(c):return json.loads(c.execute("SELECT v FROM hana_meta WHERE k='benchmark'").fetchone()['v'])
def submit(a,b):
    if len(a)!=8 or len(b)!=8 or set(a)-set('AB') or set(b)-set('AB*'):raise ValueError('문항을 모두 선택하세요.')
    token=secrets.token_urlsafe(24)
    with conn() as c:
        if phase(c,True)!='open':raise ValueError('모집이 마감되었습니다.')
        if c.execute('SELECT count(*) AS n FROM hana_responses').fetchone()['n']>=1000:raise ValueError('접수 한도입니다.')
        c.execute('INSERT INTO hana_responses(token,own,pref) VALUES(%s,%s,%s)',(digest(token),a,b))
    return token

def get_result(token):
    with conn() as c:
        p=phase(c,True);r=c.execute('SELECT status,score,feedback FROM hana_responses WHERE token=%s',(digest(token),)).fetchone()
        return p,r,bench(c) if p=='published' else {}
def delete(token):
    with conn() as c:
        p=phase(c,True);n=c.execute('DELETE FROM hana_responses WHERE token=%s',(digest(token),)).rowcount
        if n and p=='published':
            c.execute('UPDATE hana_responses SET score=NULL,status=NULL,feedback=NULL,fun=NULL');put(c,'phase','closed');put(c,'benchmark','{}')
        return n

def hero():
    st.markdown('''<div class="hero"><small>THE SCIENCE OF PREFERENCES</small><div class="heart">♡</div><h1>축제 때 놓쳤다면,<br>이번엔 확률이다.</h1>HANA MATCH · 익명 성향 통계 프로젝트</div>''',unsafe_allow_html=True)

def result_panel(s,b):
    st.markdown(f'<div class="result">{s:.1f}<small>성향 적합도 / 100점</small></div>',unsafe_allow_html=True)
    st.metric('무작위 조합 평균',f'{b:.1f}점',delta=f'{s-b:+.1f}점 (개인 점수 차이)')
    st.progress(max(0.,min(1.,s/100)))
    st.caption('익명 응답 조건의 충족도입니다. 연애 성공 확률이 아니며 상대의 신원·연락처·조합 번호는 제공하지 않습니다.')

if LIVE:
    try:init(URL)
    except Exception:
        st.error('데이터베이스 연결에 실패했습니다. 관리자 설정을 확인하세요.');st.stop()
else:st.warning('미리보기 모드 · 운영 설정이 완료되기 전에는 응답을 수집하거나 저장하지 않습니다.')
hero()
page=st.radio('메뉴',['참여하기','내 결과 확인','관리자'],horizontal=True,label_visibility='collapsed')
if page=='참여하기':
    if 'issued_token' in st.session_state:
        st.success('참여 완료! 조회 코드를 따로 보관하세요. 분실 시 복구할 수 없습니다.')
        st.code(st.session_state.issued_token,language=None)
        st.download_button('조회 코드 저장',st.session_state.issued_token,'hana_match_code.txt')
        st.stop()
    st.write('축제 부스 참여 여부와 관계없이 하나고 재학생 누구나 참여할 수 있습니다.')
    if LIVE:
        with conn() as c:p=phase(c)
        if p!='open':st.info('응답 접수가 마감되었습니다.');st.stop()
    st.caption('수집 항목: 성향·선호 응답, 조회 코드의 해시, 선택적 평가. 목적: 익명 성향 분석 및 통계 연구. 이름·학번·사진·연락처는 수집하지 않습니다.')
    if LIVE:st.write('보관 및 삭제 안내: '+RETENTION);st.write('문의: '+CONTACT)
    st.caption('제출 후 조회 코드로 응답 삭제 가능. 응답하지 않아도 불이익이 없습니다.')
    agree=st.checkbox('위 응답 데이터 수집 및 이용에 동의합니다.')
    if agree:
        with st.form('survey'):
            st.subheader('PART 01 · 나의 성향')
            own=[];pref=[]
            for i,(q,a,b) in enumerate(QUESTIONS):own.append(st.radio(f'{i+1}. {q}',[a,b],index=None,key=f'o{i}'))
            st.subheader('PART 02 · 선호하는 성향')
            for i,(q,a,b) in enumerate(QUESTIONS):pref.append(st.radio(f'{i+9}. 함께 활동할 때 선호하는 {q}',[a,b,'상관없음'],index=None,key=f'p{i}'))
            go=st.form_submit_button('제출하기' if LIVE else '예시 결과 보기',type='primary')
        if go:
            if None in own or None in pref:st.error('모든 문항을 선택하세요.')
            elif not LIVE:
                st.info('아래는 가상 점수입니다. 응답은 저장하지 않았습니다.');result_panel(87,62)
            else:
                a=''.join('A' if v==q[1] else 'B' for v,q in zip(own,QUESTIONS));b=''.join('*' if v=='상관없음' else 'A' if v==q[1] else 'B' for v,q in zip(pref,QUESTIONS))
                try:st.session_state.issued_token=submit(a,b);st.rerun()
                except ValueError as e:st.error(str(e))
                except Exception:st.error('저장 실패. 관리자에게 문의하세요.')
elif page=='내 결과 확인':
    if not LIVE:st.info('미리보기 · 실제 결과가 아닙니다.');result_panel(87,62);st.stop()
    token=st.text_input('개인 조회 코드',type='password',value=st.session_state.get('issued_token','')).strip()
    if token and len(token)<=100:
        p,r,b=get_result(token)
        if not r:st.warning('조회 코드를 확인하세요.')
        else:
            if p!='published':st.info('모집 마감 및 분석 후 결과가 공개됩니다.')
            elif r['status']=='paired':result_panel(r['score'],b['random']['mean'])
            else:st.info('이번 분석에서 개인 적합도 점수가 산출되지 않았습니다.')
            if p=='published' and r['status']=='paired':
                with st.form('feedback'):
                    sat=st.slider('결과가 납득되는 정도',1,5,3);fun=st.slider('실험의 재미',1,5,3)
                    if st.form_submit_button('선택 평가 제출'):
                        with conn() as c:
                            if phase(c,True)=='published':c.execute('UPDATE hana_responses SET feedback=%s,fun=%s WHERE token=%s AND status=%s',(sat,fun,digest(token),'paired'));st.success('저장했습니다.')
                            else:st.warning('결과 공개 상태가 변경되었습니다.')
            confirm=st.checkbox('내 응답을 삭제합니다. 삭제하면 결과 조회가 불가능합니다.')
            if st.button('내 응답 삭제',disabled=not confirm):
                if delete(token):st.session_state.pop('issued_token',None);st.success('삭제했습니다.');st.stop()
    else:st.caption('참여 완료 화면에서 발급한 조회 코드를 입력하세요.')
else:
    if not LIVE:st.info('운영 설정 후 관리자 기능이 활성화됩니다.');st.stop()
    key=st.text_input('관리자 비밀번호',type='password')
    if not key or not secrets.compare_digest(key.encode(),ADMIN.encode()):st.stop()
    with conn() as c:
        p=phase(c);rows=c.execute('SELECT id,own,pref,status,score,feedback,fun FROM hana_responses').fetchall();b=bench(c)
    st.subheader('연구 대시보드');st.write({'open':'모집 중','closed':'마감','published':'공개 완료'}[p]);st.metric('전체 응답',len(rows));st.metric('유효 응답',sum(eligible(r) for r in rows))
    if st.button('응답 마감',disabled=p!='open'):
        with conn() as c:
            if phase(c,True)=='open':put(c,'phase','closed')
        st.rerun()
    if st.button('분석 및 결과 공개',disabled=p!='closed',type='primary'):
        try:
            with conn() as c:
                if phase(c,True)!='closed':raise ValueError('먼저 마감하세요.')
                rs=c.execute('SELECT id,own,pref FROM hana_responses').fetchall();res,b=analyze(rs)
                with c.cursor() as cur:cur.executemany('UPDATE hana_responses SET status=%s,score=%s WHERE id=%s',[(s,v,i) for i,(s,v) in res.items()])
                put(c,'benchmark',json.dumps(b));put(c,'phase','published')
            st.rerun()
        except ValueError as e:st.error(str(e))
    if b:
        st.metric('추천 조합 평균',f"{b['recommended']['mean']:.2f}");st.metric('무작위 조합 평균',f"{b['random']['mean']:.2f}");st.bar_chart({'추천':[b['recommended']['mean']],'무작위':[b['random']['mean']]});st.write('추천 조합 표준편차:',b['recommended']['sd']);st.caption('동일 점수로 추천하고 평가하므로 실제 관계의 성공이나 알고리즘의 인과 효과를 뜻하지 않습니다.')
    out=io.StringIO();w=csv.writer(out);w.writerow(['valid_conditions','score','status','satisfaction','fun'])
    shuffled=rows[:];secrets.SystemRandom().shuffle(shuffled)
    for r in shuffled:w.writerow([sum(x!='*' for x in r['pref']),r['score'],r['status'],r['feedback'],r['fun']])
    st.download_button('연구용 CSV 다운로드','\ufeff'+out.getvalue(),'hana_research.csv','text/csv')
    if st.checkbox('보관 기한 종료: 모든 응답 및 결과를 영구 삭제합니다.'):
        if st.button('전체 삭제 및 마감 유지'):
            with conn() as c:
                phase(c,True);c.execute('DELETE FROM hana_responses');put(c,'benchmark','{}');put(c,'phase','closed')
            st.rerun()
