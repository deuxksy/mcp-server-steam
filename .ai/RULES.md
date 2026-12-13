# Repository Rules (SSoT)

`mcp-server-steam`은 Python(`>=3.10`)과 FastMCP(`>=3.0.2`) 기반의 Steam Web API STDIO MCP 서버다.

## Architecture & Key Paths

- `src/mcp_server_steam/__init__.py`: `__version__`, `main` export
- `src/mcp_server_steam/__main__.py`: `python -m mcp_server_steam` 진입점
- `src/mcp_server_steam/server.py`: FastMCP 서버(`mcp`), `lifespan` API 키 검증, 16개 MCP tool(profile 6, games 5, community 4, `resolve_vanity_url` 1) 및 2개 resource(`steam://config`, `steam://supported-games`), `main()`
- `src/mcp_server_steam/steam_client.py`: `SteamAPIClient` (`httpx` async), `RateLimiter`(100 req / 60s), 예외 클래스(`SteamAPIError`, `SteamRateLimitError`, `SteamAuthError`, `SteamNotFoundError`)
- `src/mcp_server_steam/config.py`: `Settings(BaseSettings)` (`.env` 로드)
- `src/mcp_server_steam/tools/{profile,games,community}.py`: 도메인별 tool 구현
- `.github/workflows/publish.yml`: `v*` 태그 push 시 `python -m build` 후 PyPI 배포(`-test` 포함 태그는 TestPyPI)

## Commands

- 의존성 설치: `uv sync`
- 로컬 서버 실행: `uv run python -m mcp_server_steam` 또는 `uv run mcp-server-steam`
- 도구 목록/호출 확인: `uv run fastmcp list src/mcp_server_steam/server.py`
- 패키지 빌드: `python -m build`
- Lint 설정: `pyproject.toml`에 `[tool.pylint.*]` (`max-line-length = 100`, `ignored-modules = ["fastmcp"]`) 정의됨. 단, 현재 `dev` dependency group과 `tests/` 디렉토리는 비어 있음.

## Engineering Principles

- 단일 MCP 서버 구조이므로 불필요한 추상화나 과도한 모듈 분할을 피하고 기존 코드 재사용과 최소 변경을 우선한다.
- `.env` 및 실제 `STEAM_API_KEY` 값을 코드, 문서, 커밋에 포함하지 않는다.

## Non-obvious Gotchas

- **버전 2곳 동기화**: 릴리즈 시 `pyproject.toml` (`version`)과 `src/mcp_server_steam/__init__.py` (`__version__`)를 반드시 함께 갱신한다. (`server.py`와 `steam://config`는 `__version__`을 참조함)
- **런타임 API 키 검증**: `STEAM_API_KEY`는 모듈 import 시점이 아니라 `server.py`의 `lifespan` 시작 시점에 검증된다.
- **`fastmcp list` 환경변수**: `mcp.client.stdio`가 자식 프로세스 환경을 sanitize하므로 `uv run fastmcp list src/mcp_server_steam/server.py` 실행 시 쉘 환경변수 대신 작업 디렉터리의 `.env` 파일에 `STEAM_API_KEY`가 있어야 한다.
- **LICENSE 파일 누락**: `pyproject.toml`과 `MANIFEST.in`이 루트 `LICENSE`를 참조하지만 현재 저장소에 `LICENSE` 파일이 없다.

## Git & Release

- `main` 브랜치 중심의 GitHub Flow를 사용한다.
- 파괴적 파일 삭제·git 작업 및 `git commit`은 사용자 승인 후 수행한다.
- 커밋 메시지는 Conventional Commits를 따른다 (영문 prefix + 한국어 내용, 예: `feat: 신규 기능 추가`).
- `git push`는 사용자가 명시적으로 요청할 때만 다른 명령과 결합(`&&`, `;`)하지 않고 단독 실행한다.
- 정식 배포는 SemVer 태그(`v1.x.y`) push로 `.github/workflows/publish.yml`을 트리거한다.

## Protected Docs

- `.ai/CONTEXT.md`, `.ai/ROADMAP.md` 수정 전에는 사용자 승인을 받는다.
