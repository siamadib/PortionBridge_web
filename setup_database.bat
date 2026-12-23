@echo off
echo Setting up PortionBridge Database on XAMPP MySQL...
echo.
set MYSQL_EXE=D:\xampp\mysql\bin\mysql.exe
if not exist "%MYSQL_EXE%" (
    set MYSQL_EXE=C:\xampp\mysql\bin\mysql.exe
)
if not exist "%MYSQL_EXE%" (
    echo [ERROR] XAMPP MySQL not found! Please check your XAMPP installation.
    pause
    exit /b 1
)
"%MYSQL_EXE%" -u root -e "CREATE DATABASE IF NOT EXISTS portionbridge CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
"%MYSQL_EXE%" -u root portionbridge < "%~dp0database\main_schema.sql"
"%MYSQL_EXE%" -u root portionbridge < "%~dp0database\triggers.sql"
"%MYSQL_EXE%" -u root portionbridge < "%~dp0database\dummy_data.sql"
echo.
echo Database setup completed!
pause
