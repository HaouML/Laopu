@echo off
cd /d "%~dp0"
where pythonw >nul 2>nul
if %errorlevel%==0 (
  start "" pythonw "LaopuPublisher.pyw"
) else (
  where python >nul 2>nul
  if %errorlevel%==0 (
    start "" python "LaopuPublisher.pyw"
  ) else (
    echo 未找到 Python，请先安装 Python 3 并加入 PATH。
    pause
  )
)
