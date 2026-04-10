from flask import Flask, request, jsonify
from datetime import datetime
import pytz
import requests

app = Flask(**name**)

# ──────────────────────────────────────────────

# 1) 학교 코드 검색

# GET /search?name=학교명

# 예: /search?name=한국고등학교

# ──────────────────────────────────────────────

@app.route(’/search’, methods=[‘GET’])
def search_school():
name = request.args.get(‘name’, ‘’)
url = f”https://comci.kr:4082/Json?{name}”
try:
res = requests.get(url, timeout=5)
data = res.json()
results = []
for school in data.get(‘학교검색’, []):
results.append({
“이름”: school.get(‘학교명’),
“코드”: school.get(‘학교코드’),
“주소”: school.get(‘주소’)
})
return jsonify(results)
except Exception as e:
return jsonify({“error”: str(e)}), 500

# ──────────────────────────────────────────────

# 2) 시간표 조회 스킬 엔드포인트

# 카카오 오픈빌더가 POST로 호출

# 오픈빌더 파라미터: grade (학년), classNum (반)

# ──────────────────────────────────────────────

SCHOOL_CODE = “YOUR_SCHOOL_CODE”  # ← 여기에 학교 코드 입력

SUBJECT_MAP = {
“1”: “국어”, “2”: “도덕”, “3”: “사회”, “4”: “역사”, “5”: “수학”,
“6”: “과학”, “7”: “기술가정”, “8”: “정보”, “9”: “체육”, “10”: “음악”,
“11”: “미술”, “12”: “영어”, “13”: “한문”, “14”: “일본어”, “15”: “중국어”,
“0”: “없음”
}

DAY_NAMES = [“월”, “화”, “수”, “목”, “금”]

def get_today_weekday(timezone_str):
“”“사용자 시간대 기준 오늘 요일 반환 (0=월 ~ 4=금, 주말이면 None)”””
tz = pytz.timezone(timezone_str or “Asia/Seoul”)
now = datetime.now(tz)
hour = now.hour
weekday = now.weekday()  # 0=월 ~ 6=일

```
# 오후 4시 이후면 다음 날 시간표 제공
if hour >= 16:
    weekday += 1

if weekday >= 5:  # 주말
    return None, now
return weekday, now
```

def fetch_timetable(school_code, grade, class_num):
“”“컴시간 API에서 시간표 가져오기”””
url = f”https://comci.kr:4082/St?{school_code}&{grade}&{class_num}&0”
res = requests.get(url, timeout=5)
return res.json()

def parse_timetable(data, weekday):
“”“특정 요일의 시간표 텍스트로 변환”””
try:
# 컴시간 응답 구조: data[‘시간표’][교시][요일]
timetable = data.get(‘시간표’, [])
result = []
for period_idx, period in enumerate(timetable):
subject_code = str(period[weekday])
subject_name = SUBJECT_MAP.get(subject_code, subject_code)
if subject_name != “없음”:
result.append(f”{period_idx + 1}교시: {subject_name}”)
return “\n”.join(result) if result else “시간표 정보가 없어요.”
except Exception as e:
return f”파싱 오류: {str(e)}”

@app.route(’/timetable’, methods=[‘POST’])
def timetable():
body = request.get_json()

```
# 카카오에서 파라미터 꺼내기
params = body.get('action', {}).get('params', {})
grade = params.get('grade', '1')       # 학년 (오픈빌더 엔티티)
class_num = params.get('classNum', '1') # 반 (오픈빌더 엔티티)
timezone_str = body.get('userRequest', {}).get('timezone', 'Asia/Seoul')

# 오늘 요일 계산
weekday, now = get_today_weekday(timezone_str)

if weekday is None:
    return kakao_response("오늘은 주말이라 시간표가 없어요 😄\n월~금에 다시 물어봐 주세요!")

day_name = DAY_NAMES[weekday]
hour = now.hour
timing_msg = f"(오후 4시 이후라 내일 {day_name}요일 시간표예요)" if hour >= 16 else f"({day_name}요일 시간표)"

try:
    data = fetch_timetable(SCHOOL_CODE, grade, class_num)
    timetable_text = parse_timetable(data, weekday)
    message = f"📚 {grade}학년 {class_num}반 {timing_msg}\n\n{timetable_text}"
except Exception as e:
    message = f"시간표를 불러오지 못했어요 😥\n오류: {str(e)}"

return kakao_response(message)
```

# ──────────────────────────────────────────────

# 3) 카카오 응답 포맷 헬퍼

# ──────────────────────────────────────────────

def kakao_response(text):
return jsonify({
“version”: “2.0”,
“template”: {
“outputs”: [
{
“simpleText”: {
“text”: text
}
}
]
}
})

if **name** == ‘**main**’:
app.run(host=‘0.0.0.0’, port=5000, debug=True)


@app.route('/ping')
def ping():
    return 'OK', 200

