# Real Estate News Summary

RSS 피드에서 부동산 뉴스를 수집하고, 기사 제목과 설명을 기반으로 한국어 Markdown 요약을 만드는 CLI 프로그램입니다.
기본 설정은 Google News RSS의 한국 부동산 관련 검색어를 사용합니다.

## 주요 기능

- 한국 부동산 관련 기본 검색어로 RSS 뉴스 수집
- `--query`로 관심 키워드 추가 검색
- `--feed-url`로 원하는 RSS 피드 직접 지정
- 부동산 핵심 키워드 기반 기사 정렬 및 추출 요약
- Markdown 형식으로 표준 출력 또는 파일 저장

## 설치

```bash
python -m pip install -e .
```

## 사용법

기본 부동산 뉴스 요약:

```bash
real-estate-news-summary
```

관심 키워드 지정:

```bash
real-estate-news-summary --query "서울 아파트 전세" --query "주택담보대출 금리"
```

결과를 파일로 저장:

```bash
real-estate-news-summary --limit 15 --points 7 --output summary.md
```

특정 RSS 피드 사용:

```bash
real-estate-news-summary --feed-url "https://news.google.com/rss/search?q=부동산&hl=ko&gl=KR&ceid=KR:ko"
```

## 출력 예시

```markdown
# 부동산 뉴스 10건의 핵심 키워드는 아파트, 전세, 금리입니다.

## 주요 키워드
아파트, 전세, 금리, 매매, 공급

## 핵심 요약
- 서울 아파트 전세 가격이 ...
- 주택담보대출 금리 변화가 ...

## 참고 기사
1. [기사 제목](https://example.com) - 2026-05-14 09:00 / 언론사
```

## 개발 및 테스트

```bash
python -m unittest discover -s tests
```
