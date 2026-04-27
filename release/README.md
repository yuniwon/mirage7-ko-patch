# Release Directory

나중에 런처와 패치 패키지를 빌드할 때 쓰는 로컬 출력 폴더다.

GitHub Release에는 원본 게임 파일을 포함하지 않고, 사용자의 로컬 설치본에 적용 가능한 패치 산출물만 올린다.

## Current Playtest Package

Build command:

```powershell
python tools\release\build_release.py --game-root "C:\Games\Mirage 7"
```

Output:

- `release\Mirage7KoreanPatch-v0.1.0-playtest.2.zip`

Package contents:

- `Mirage7KoreanPatch.exe`
- GUI install/restore flow for double-click users
- Korean TextAsset payload
- BepInEx runtime files needed by Mirage 7
- `Mirage7AddressablesCrcBypass.dll`
- `Mirage7KoreanFontFallback.dll`
- `README_KO.txt`
- `THIRD_PARTY_NOTICES.txt`
