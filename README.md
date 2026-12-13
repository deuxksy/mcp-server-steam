# mcp-server-steam

> **AI** 를 활용해 생성된 프로젝트입니다.

mcp-server-steam은 Steam Web API를 MCP(Model Context Protocol) 서버로 제공하는 Python 패키지입니다. Claude Desktop처럼 MCP를 지원하는 클라이언트에 등록하면 별도 코딩 없이 자연어로 Steam 데이터를 조회할 수 있습니다. 사용자 프로필·친구·소유 게임·플레이 시간·레벨·업적(6개), 게임 상세·뉴스·검색·업적 통계(5개), 워크샵·리뷰·밴 상태(4개), vanity URL 변환(1개)의 16개 도구와 2개 리소스를 FastMCP 기반으로 제공합니다. Steam API 키만 있으면 `pip install mcp-server-steam`으로 설치해 바로 사용할 수 있어, Steam 데이터를 분석하려는 일반 사용자와 MCP 클라이언트 사용자에게 적합합니다.

- [주요 기능](#주요-기능)
- [빠른 시작](#빠른-시작)
- [문서](#문서)
- [기여](#기여)
- [참고 자료](#참고-자료)
- [라이선스](#라이선스)

## 주요 기능

- **사용자 프로필 및 통계**
  - 프로필 정보 (닉네임, 아바타, 계정 상세)
  - 친구 목록
  - 소유 게임 라이브러리
  - 플레이시간 데이터
  - 최근 플레이한 게임
  - Steam 레벨
  - 업적 진행상황

- **게임 정보 및 스토어**
  - 게임 상세 정보 및 메타데이터
  - 스토어 가격 및 할인 정보
  - 뉴스 및 업데이트
  - 게임 검색
  - 특정 게임의 업적 데이터

- **커뮤니티 기능**
  - Steam 워크샵 아이템
  - 사용자 리뷰
  - VAC 및 게임 밴 상태

## 빠른 시작

1. Steam Web API 키를 발급받습니다: <https://steamcommunity.com/dev/apikey>
2. PyPI에서 설치합니다:

   ```bash
   pip install mcp-server-steam
   ```

3. MCP 클라이언트에 서버를 등록하고 `STEAM_API_KEY`를 환경 변수로 넘깁니다. Claude Desktop 설정 예시는 [Claude Desktop 설정 방법](./docs/okf/how-to/claude-desktop-setup.md)를 참고하세요.

## 문서

### Tutorials

- [AI 사용 예시 (OKF 허브)](./docs/okf/README.md#tutorials) - 도구를 조합해 프로필 조회, 게임 라이브러리 분석, 업적 확인을 수행하는 예시

### How-To Guides

- [설치·클라이언트 설정 가이드 (OKF 허브)](./docs/okf/README.md#how-to-guides) - PyPI·소스 설치, 서버 실행, Claude Desktop 설정, 문제 해결

### Reference

- [문서 안내](./docs/README.md) - `docs/` 하위 디렉터리의 역할
- [OKF 문서 색인](./docs/okf/README.md) - `docs/okf/` 전체 문서의 Diátaxis 4분면 색인 (도구·API 사양 포함)

### Explanation

- [설명 문서 (OKF 허브)](./docs/okf/README.md#explanation) - 현재 작성된 아키텍처·설계 설명 문서 없음

## 기여

기여를 환영합니다! 이슈나 풀 리퀘스트를 자유롭게 제출해 주세요.

## 참고 자료

- [Steam Web API 문서](https://steamapi.xpaw.me/)
- [FastMCP 문서](https://gofastmcp.com/)
- [Steam Community 개발자 포털](https://steamcommunity.com/dev)

## 라이선스

MIT License - 자세한 내용은 LICENSE 파일을 참조하세요
