# 설치 및 사용 방법

mcp-server-steam을 설치하고 실행하는 절차입니다.

- [PyPI에서 설치](#pypi에서-설치)
- [소스에서 설치](#소스에서-설치)
- [서버 실행](#서버-실행)
- [MCP 클라이언트 설정](#mcp-클라이언트-설정)
- [FastMCP CLI로 테스트](#fastmcp-cli로-테스트)

## PyPI에서 설치

PyPI에 게시된 후 다음과 같이 설치할 수 있습니다:

```bash
pip install mcp-server-steam
```

설치 후 다음과 같이 실행합니다:

```bash
mcp-server-steam
```

## 소스에서 설치

또는 소스 코드에서 직접 설치합니다:

1. 저장소 클론:
```bash
git clone <repository-url>
cd mcp-server-steam
```

2. uv로 의존성 설치:
```bash
uv sync
```

3. 패키지 설치:
```bash
uv pip install -e .
```

4. Steam Web API 키 발급:
   - https://steamcommunity.com/dev/apikey 방문
   - Steam 계정으로 로그인
   - 도메인 등록 후 API 키 복사

4. 환경 설정:

**중요**: `.env` 파일에 API 키를 설정해야 합니다.

```bash
# .env.example을 복사해서 .env 파일 생성
cp .env.example .env

# .env 파일을 텍스트 편집기로 열어서 STEAM_API_KEY 추가
# 예: STEAM_API_KEY=YOUR_API_KEY_HERE

# (선택사항) Steam ID를 기본값으로 설정하려면:
# STEAM_USER_ID=76561198XXXXXXXXXXX
```

**API 키 발급**: https://steamcommunity.com/dev/apikey

## 서버 실행

```bash
# PyPI에서 설치한 경우
mcp-server-steam

# 소스에서 개발 중인 경우
uv run python -m mcp_server_steam
```

서버가 STDIO 전송 방식으로 시작되며, Claude Desktop 같은 MCP 클라이언트에서 사용할 수 있습니다.

## MCP 클라이언트 설정

일반적으로는 PyPI 버전을 사용하는 것이 좋습니다:

```json
{
  "mcpServers": {
    "steam": {
      "command": "uvx",
      "args": ["mcp-server-steam"],
      "env": {
        "STEAM_API_KEY": "${STEAM_API_KEY}",
        "STEAM_USER_ID": "${STEAM_USER_ID}"
      }
    }
  }
}
```

## FastMCP CLI로 테스트

```bash
# 사용 가능한 도구 목록 보기
uv run fastmcp list src/mcp_server_steam/server.py

# 도구 호출 테스트
uv run fastmcp call src/mcp_server_steam/server.py get_user_profile steam_id=76561198000000000
```
