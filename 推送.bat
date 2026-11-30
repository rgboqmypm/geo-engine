@echo off
setlocal
cd /d "%~dp0"

echo ==========================================
echo   推送 geo-engine 到 GitHub
echo ==========================================
echo.

set "GIT="
for %%P in (
 "D:\Program Files\WorkBuddy\resources\vendor\PortableGit\mingw64\bin\git.exe"
 "C:\Program Files\Git\cmd\git.exe"
 "C:\Program Files (x86)\Git\cmd\git.exe"
 "C:\Users\%USERNAME%\AppData\Local\Programs\Git\cmd\git.exe"
) do if not defined GIT if exist %%P set "GIT=%%~P"

if not defined GIT (
  echo [错误] 找不到 git
  echo.
  echo 两个办法，任选一个：
  echo   1. 装 Git for Windows: https://git-scm.com/download/win  装完重新双击本文件
  echo   2. 不用脚本：打开 github.com/rgboqmypm/geo-engine
  echo      点 Add file - Upload files，把整个文件夹拖进去
  echo.
  pause
  exit /b 1
)

echo 使用 git: %GIT%
"%GIT%" --version
echo.
echo 前提：已在 GitHub 网页建好 public 仓库 geo-engine
echo 没建的话：打开 github.com/new ，名字填 geo-engine，
echo           选 Public，不要勾 Add README。
echo.
pause
echo.

"%GIT%" config user.name "qiuhuanliang"
"%GIT%" config user.email "qhl@szdstouch.com"
"%GIT%" branch -M main
"%GIT%" remote remove origin 2>nul
"%GIT%" remote add origin https://github.com/rgboqmypm/geo-engine.git

echo 正在推送，如果弹出登录窗口就用 GitHub 账号授权...
echo.
"%GIT%" push -u origin main

if %errorlevel%==0 (
  echo.
  echo [成功] 推送完成。下一步：
  echo   1. 仓库 - Settings - Pages
  echo   2. Source 选 Deploy from a branch
  echo   3. Branch 选 main，目录选 /docs，Save
  echo   4. Actions 页面点 Run workflow 测一次
) else (
  echo.
  echo [失败] 按顺序检查：
  echo   1. 仓库是否已在网页建好（名字必须一模一样：geo-engine）
  echo   2. 浏览器能否打开 github.com
  echo   3. 如果提示要密码：GitHub 不支持密码，要用 Token。
  echo      Settings - Developer settings - Personal access tokens
  echo      - Tokens classic - Generate new token，勾 repo 权限
  echo      用户名填 rgboqmypm，密码粘贴 Token。
)

echo.
pause
