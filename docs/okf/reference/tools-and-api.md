# 도구 및 API

mcp-server-steam이 제공하는 도구, 리소스, ID 체계, 속도 제한, 프로젝트 구조, 에러 처리를 정리합니다.

- [사용 가능한 도구](#사용-가능한-도구)
- [리소스](#리소스)
- [Steam ID vs App ID](#steam-id-vs-app-id)
- [속도 제한 (Rate Limiting)](#속도-제한-rate-limiting)
- [프로젝트 구조](#프로젝트-구조)
- [에러 처리](#에러-처리)

## 사용 가능한 도구

### 프로필 도구
- `get_user_profile` - Steam 사용자 프로필 조회
- `get_friends_list` - 친구 목록 조회
- `get_owned_games` - 소유한 모든 게임 조회
- `get_recently_played_games` - 최근 플레이한 게임 조회
- `get_steam_level` - Steam 레벨 조회
- `get_player_achievements` - 특정 게임의 업적 진행상황 조회

### 게임 도구
- `get_game_details` - 스토어에서 게임 정보 조회
- `get_game_news` - 게임 뉴스 및 업데이트 조회
- `get_global_achievement_percentages` - 전체 업적 통계 조회
- `search_games` - Steam에서 게임 검색
- `get_game_schema` - 업적 및 통계 스키마 조회

### 커뮤니티 도구
- `get_workshop_items` - Steam 워크샵 아이템 조회
- `get_workshop_item_details` - 워크샵 아이템 상세 정보
- `get_user_reviews` - 게임 사용자 리뷰 조회
- `get_player_bans` - VAC 및 게임 밴 상태 조회

### 유틸리티 도구
- `resolve_vanity_url` - Vanity URL을 Steam ID로 변환

### 가격·할인 도구 (선택, `ITAD_API_KEY` 필요)
- `get_wishlist_deals` - Steam 위시리스트 게임의 현재 최저가·할인율·역대 최저가 조회
- `get_game_deals` - 지정한 App ID의 상점별 최저가·역대 최저가 조회

## 리소스

- `steam://config` - 서버 설정. `itad_enabled`로 가격·할인 도구 사용 가능 여부를 알려준다
- `steam://supported-games` - 일반적인 게임 App ID 목록

## Steam ID vs App ID

- **Steam ID (SteamID)**: 64비트 사용자 계정 ID (예: 76561198000000000)
- **App ID (AppID)**: Steam 스토어에서의 게임 식별자 (예: CS2의 경우 730)

커스텀 프로필 URL을 Steam ID로 변환하려면 `resolve_vanity_url`을 사용하세요.

## 속도 제한 (Rate Limiting)

서버는 Steam API 제한을 준수하기 위해 속도 제한을 구현합니다:
- 분당 100회 요청
- 오류 발생 시 자동 지수 백오프
- 속도 제한 응답에 대한 적절한 에러 처리

## 프로젝트 구조

```text
mcp-server-steam/
├── src/
│   └── mcp_server_steam/
│       ├── __init__.py
│       ├── __main__.py        # 메인 진입점
│       ├── server.py          # MCP 서버
│       ├── steam_client.py    # Steam API 클라이언트
│       ├── config.py          # 설정
│       └── tools/             # 도구 모듈
│           ├── __init__.py
│           ├── profile.py     # 사용자 프로필 도구
│           ├── games.py       # 게임 정보 도구
│           └── community.py   # 커뮤니티 도구
├── pyproject.toml             # 프로젝트 설정 및 의존성
├── README.md                  # 프로젝트 안내
├── tests/                     # 단위 테스트 (pytest)
├── docs/                      # Diátaxis 문서
├── .env                       # API 키 (git에 포함되지 않음)
└── .env.example               # 환경변수 템플릿
```

## 에러 처리

서버는 다음 경우에 명확한 에러 메시지를 제공합니다:
- 유효하지 않은 Steam ID 또는 App ID
- API 키 누락
- 속도 제한 초과
- 네트워크 오류
- Steam API 오류
