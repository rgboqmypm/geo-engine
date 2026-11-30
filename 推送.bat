@echo off
cd /d "%~dp0"

echo ==========================================
echo   推送 geo-engine 到 GitHub
echo ==========================================
echo.
echo 前提：已经在 GitHub 网页建好 public 仓库 geo-engine
echo 没建的话：打开 github.com/new ，名字填 geo-engine，
echo           选 Public，不要勾 Add README。
echo.
pause
echo.

git config user.name "qiuhuanliang"
git config user.email "qhl@szdstouch.com"

git branch -M main
git remote remove origin 2>nul
git remote add origin https://github.com/rgboqmypm/geo-engine.git

echo 正在推送，如果弹出登录窗口就用 GitHub 账号授权...
echo.
git push -u origin main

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
  echo      生成方法：GitHub - Settings - Developer settings
  echo                - Personal access tokens - Tokens(classic)
  echo                - Generate new token，勾选 repo 权限
  echo      然后在弹出的窗口里，用户名填 rgboqmypm，密码粘贴 Token。
)

echo.
pause
