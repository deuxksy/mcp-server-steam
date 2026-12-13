# AI 사용 예시

MCP 클라이언트의 AI가 mcp-server-steam 도구를 사용하는 예시입니다.

- [예시 1: 사용자 프로필 조회](#예시-1-사용자-프로필-조회)
- [예시 2: 게임 라이브러리 분석](#예시-2-게임-라이브러리-분석)
- [예시 3: 게임 검색 및 상세 정보](#예시-3-게임-검색-및-상세-정보)
- [예시 4: 업적 확인](#예시-4-업적-확인)
- [예시 5: 워크샵 모드 찾기](#예시-5-워크샵-모드-찾기)
- [AI를 위한 팁](#ai를-위한-팁)

## 예시 1: 사용자 프로필 조회

```text
사용자: "내 Steam 프로필 조회해줘"
AI: resolve_vanity_url을 호출하여 vanity URL을 Steam ID로 변환
AI: get_user_profile을 호출하여 프로필 정보 조회
```

## 예시 2: 게임 라이브러리 분석

```text
사용자: "내 게임 목록 보여줘"
AI: get_user_profile로 Steam ID 획득
AI: get_owned_games로 소유 게임 목록 조회
AI: 플레이타임 기준으로 정렬하고 상위 게임 요약
```

## 예시 3: 게임 검색 및 상세 정보

```text
사용자: "엘든 링 GO 정보 알려줘"
AI: search_games로 "ELDEN RING" 검색
AI: get_game_details로 상세 정보, 가격, 장르 조회
```

## 예시 4: 업적 확인

```text
사용자: "내 염완의 왕 게임 업적이 어떻게 돼?"
AI: get_owned_games로 게임 목록 확인
AI: get_player_achievements로 염완의 왕 업적 조회
AI: get_global_achievement_percentages로 전체 플레이어 대비 비교
```

## 예시 5: 워크샵 모드 찾기

```text
사용자: "스카이림 모드 추천해줘"
AI: search_games로 스타필드 스카이림(Skyrim, App ID: 72850) 검색
AI: get_workshop_items로 인기 모드 목록 조회
AI: get_workshop_item_details로 특정 모드 상세 정보 확인
```

## AI를 위한 팁

1. **도구 사용 순서**: `resolve_vanity_url` → `get_user_profile` → 다른 도구들
2. **데이터 효율성**: `include_app_info=True`로 한 번에 게임 정보까지 가져오기
3. **오류 처리**: Steam ID가 유효하지 않으면 vanity URL 변환 먼저 시도
4. **언어 설정**: 한국 사용자를 위한 `language="korean"` 또는 `language="english"` 파라미터 활용
