# Stochastic Chart · 5 · 10 · 20

캔들 + 이동평균(5·10·20)과 Slow 스토캐스틱 3단(5-3-3, 10-6-6, 20-12-12)을 보여주는 정적 웹앱.

- 일/주/월봉 전환 (주·월봉의 5·10·20은 해당 봉 개수 기준)
- 시세: GitHub Actions가 Yahoo Finance에서 받아 Pages에 함께 배포 (평일 하루 1회 종가, 실시간 아님)
- 종목 추가: `tickers.json` 수정 후 push
- 그 밖의 종목: CSV 열기 (Date, Open, High, Low, Close)

## 배포
1. Settings → Pages → Source를 **GitHub Actions**로 설정
2. Actions 탭에서 `Fetch prices and deploy` 실행

참고용 도구이며 투자 조언이 아닙니다. 저장소가 60일간 활동이 없으면 GitHub이 예약 실행을 끌 수 있습니다.
