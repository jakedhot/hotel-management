@echo off
echo 📡 Starting Public Tunnel...
echo This will create a public URL for your app
echo.
echo Keep this window open to keep your app accessible
echo.
ssh -R 80:localhost:5000 serveo.net
pause