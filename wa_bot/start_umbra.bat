@echo off
title UMBRA DAEMON
:start
node wa-chatbot.js
echo Bot crash. Restarting...
goto start