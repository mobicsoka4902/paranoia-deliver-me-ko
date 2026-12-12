@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
title 妄想症 Deliver Me 한글패치 v1.0.0
cd /d "%~dp0"
set "XD=%~dp0korean_patch\xdelta3.exe"
set "ERR=0"
echo ================================================
echo  妄想症 Deliver Me (중국어판) 비공식 한국어 패치 v1.0.0
echo ================================================
echo.
if not exist "%XD%" (
  echo [오류] korean_patch 폴더를 찾을 수 없습니다.
  echo        압축 안의 파일을 모두 게임 폴더^(MyGame^)에 풀었는지 확인해 주세요.
  goto :end
)
set "D=%~dp0DeliverMe_Data"
if not exist "%D%\level0" (
  echo [오류] 게임 데이터 폴더^(DeliverMe_Data^)를 찾을 수 없습니다.
  echo        이 파일을 게임 폴더^(MyGame^) 안에서 실행해 주세요.
  echo        Steam 라이브러리에서 게임 우클릭 - 관리 - 로컬 파일 보기
  goto :end
)
call :apply "%D%\level0" level0 b63ef30d39c41e8d2b6582079474536b 7deb9a85e035482788b4fb0d7c3f50e4
call :apply "%D%\sharedassets0.assets" sharedassets0 d58ced83bbcd7edce6d725fc7c60b9fd 1b0c4c334016f5e16910eb1c21edbc9f
call :apply "%D%\resources.assets" resources 6ec2544814cff85bf83ae6d4cb8744ef cd06971c699015ca886dad3cf01b3b51
echo.
if "%ERR%"=="0" (
  echo 완료했습니다. 게임을 켜면 한국어로 나옵니다.
) else (
  echo 일부 파일을 적용하지 못했습니다. 위 메시지를 확인해 주세요.
  echo 게임 파일이 바뀌었다면 Steam에서 게임 우클릭 - 속성 - 설치된 파일 - "게임 파일 무결성 확인" 후 다시 실행해 주세요.
)
:end
echo.
pause
exit /b

:apply
set "F=%~1"
set "P=%~dp0korean_patch\%~2.xdelta"
set "NAME=%~nx1"
if not exist "%F%" (
  echo   [오류] !NAME! 파일이 없습니다.
  set "ERR=1"
  exit /b
)
call :md5 "%F%"
if /i "!H!"=="%~4" (
  echo   !NAME! : 이미 한글패치가 적용되어 있습니다.
  exit /b
)
if /i not "!H!"=="%~3" (
  echo   [오류] !NAME! : 원본 파일과 다릅니다. 게임 버전이 다르거나 다른 패치가 적용된 상태입니다.
  set "ERR=1"
  exit /b
)
echo   !NAME! : 적용 중...
set "T=%~dp0korean_patch"
"%XD%" -d -f -B 1073741824 -s "%F%" "%P%" "%T%\out.tmp" >nul 2>&1
if errorlevel 1 (
  echo   [오류] !NAME! : 패치를 적용하지 못했습니다.
  del /q "%T%\out.tmp" 2>nul
  set "ERR=1"
  exit /b
)
call :md5 "%T%\out.tmp"
if /i not "!H!"=="%~4" (
  echo   [오류] !NAME! : 적용 결과가 맞지 않습니다.
  del /q "%T%\out.tmp"
  set "ERR=1"
  exit /b
)
move /y "%T%\out.tmp" "%F%" >nul
echo   !NAME! : 완료
exit /b

:md5
set "H="
for /f "skip=1 delims=" %%h in ('certutil -hashfile "%~1" MD5') do (
  if not defined H set "H=%%h"
)
set "H=!H: =!"
exit /b
