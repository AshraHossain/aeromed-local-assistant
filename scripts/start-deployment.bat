@echo off
REM AeroMed Deployment Start Script (Windows)
REM Validates environment and starts Docker Compose deployment
REM
REM Usage: start-deployment.bat [--env-file FILE]

setlocal enabledelayedexpansion

set "ENV_FILE=.env"
set "DETACH=true"

REM Parse arguments
:parse_args
if "%~1"=="" goto args_done
if "%~1"=="--env-file" (
    set "ENV_FILE=%~2"
    shift
    shift
    goto parse_args
)
if "%~1"=="--no-detach" (
    set "DETACH=false"
    shift
    goto parse_args
)
shift
goto parse_args

:args_done
cls
echo ========================================
echo AeroMed Deployment Start Script
echo ========================================
echo.

REM Check if docker-compose is available
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo X Error: docker-compose is not installed
    echo   Visit: https://docs.docker.com/compose/install/
    exit /b 1
)

REM Check if docker daemon is running
docker info >nul 2>&1
if errorlevel 1 (
    echo X Error: Docker daemon is not running
    echo   Start Docker and try again
    exit /b 1
)

REM Validate docker-compose.yml exists
if not exist "docker-compose.yml" (
    echo X Error: docker-compose.yml not found
    echo   Run this script from the project root directory
    exit /b 1
)

echo Pre-deployment Checks
echo ---------

REM Check if containers already running
docker-compose ps 2>nul | find "Up" >nul
if errorlevel 0 (
    echo W Warning: Containers already running
    echo   Run 'docker-compose down' to stop first
)

echo.
echo Starting Deployment
echo ---------

if "!DETACH!"=="true" (
    echo Starting in background...
    docker-compose up -d
    if errorlevel 1 (
        echo X Failed to start services
        exit /b 1
    )

    echo.
    echo Waiting for services to be healthy...
    timeout /t 5 /nobreak

    echo.
    echo ========================================
    echo Deployment Status
    echo ========================================
    docker-compose ps

    echo.
    echo Health Check
    echo ---------

    REM Try to reach health endpoint
    set /a retry_count=0
    :health_check_loop
    if !retry_count! geq 30 (
        echo W API health check timeout
        echo   Check logs with: docker-compose logs aeromed-api
        goto deployment_done
    )

    powershell -Command "try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12; $response = Invoke-WebRequest -Uri 'http://localhost:8000/health' -UseBasicParsing -TimeoutSec 1 -ErrorAction Stop; if ($response.StatusCode -eq 200) { exit 0 } else { exit 1 } } catch { exit 1 }" >nul 2>&1

    if errorlevel 1 (
        set /a retry_count+=1
        timeout /t 1 /nobreak >nul
        goto health_check_loop
    )

    echo ^ API health check passed
) else (
    docker-compose up
    if errorlevel 1 (
        echo X Failed to start services
        exit /b 1
    )
)

:deployment_done
echo.
echo ========================================
echo Next Steps
echo ========================================
echo.
echo View logs:
echo   docker-compose logs --follow
echo.
echo Test the API:
echo   curl http://localhost:8000/health
echo.
echo Run benchmarks:
echo   docker exec -it aeromed-api python benchmark_models.py
echo.
echo Stop deployment:
echo   docker-compose down
echo.
