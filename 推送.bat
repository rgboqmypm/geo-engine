@echo off
chcp 65001 >nul
cd /d %~dp0

echo ==========================================
echo  推送 geo-engine 到 GitHub
echo ==========================================
echo.
echo 前提：你已经在 GitHub 网页上建好了仓库 geo-engine
echo       地址应为 https://github.com/rgboqmypm/geo-engine
echo.

git branch -M main
git remote remove origin 2>nul
git remote add origin https://github.com/rgboqmypm/geo-engine.git

echo 正在推送，若弹出登录窗口请用 GitHub 账号授权...
echo.
git push -u origin main

if %errorlevel%==0 (
  echo.
  echo [成功] 推送完成。
  echo 下一步：GitHub 仓库 - Settings - Pages - Source 选 "Deploy from a branch"
  echo         Branch 选 main，目录选 /docs，保存。
) else (
  echo.
  echo [失败] 请检查：仓库是否已创建、账号是否有权限、网络是否可访问 github.com
)

echo.
pause
