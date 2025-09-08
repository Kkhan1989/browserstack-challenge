/*
  Jenkinsfile — BrowserStack Tech Challenge (Windows agent)

  - Creates Python venv
  - Installs deps
  - Runs pytest in parallel across Win10 Chrome, macOS Firefox, Samsung S22
  - Publishes JUnit + clickable HTML report
  - Triggers on GitHub push (use webhook) or switch to pollSCM below
*/

pipeline {
  agent any

  // If you can't expose Jenkins to GitHub, comment githubPush() and use pollSCM below
  triggers {
    githubPush()
    // pollSCM('H/5 * * * *')   // <- alternative: poll every ~5 min
  }

  environment {
    // Inject BrowserStack creds (ID must match what you created in Jenkins)
    BS = credentials('browserstack-creds')  // exposes BS_USR / BS_PSW
    PYTHONUNBUFFERED = '1'
  }

  options { timestamps() }

  stages {
    stage('Checkout') {
      steps {
        checkout scm
      }
    }

    stage('Set up Python venv') {
      steps {
        bat '''@echo off
setlocal EnableExtensions
set "PY_EXE="
where python >nul 2>&1 && set "PY_EXE=python"
if not defined PY_EXE (
  where py >nul 2>&1 && set "PY_EXE=py -3"
)
if not defined PY_EXE (
  echo [ERROR] Python not found on PATH for the Jenkins service user. >&2
  exit /b 1
)
echo Using: %PY_EXE%
%PY_EXE% -V
%PY_EXE% -m venv .venv
'''
        bat '.venv\\Scripts\\python -m pip install --upgrade pip'
      }
    }

    stage('Install dependencies') {
      steps {
        bat '.venv\\Scripts\\pip install -r requirements.txt'
      }
    }

    stage('Run tests (3 in parallel)') {
      steps {
        bat 'mkdir reports || ver>nul'
        withEnv([
          "BROWSERSTACK_USERNAME=${BS_USR}",
          "BROWSERSTACK_ACCESS_KEY=${BS_PSW}",
          // demo site creds are public test values, safe to inline
          "BSTACK_DEMO_USERNAME=demouser",
          "BSTACK_DEMO_PASSWORD=testingisfun99",
          "PYTHONPATH=${WORKSPACE}"
        ]) {
          bat '.venv\\Scripts\\pytest -v -n 3 --junitxml=reports\\junit.xml --html=reports\\report.html --self-contained-html'
        }
      }
    }
  }

  post {
    always {
      // test results visible in Jenkins "Test Result"
      junit 'reports\\junit.xml'

      // clickable HTML report link in the build sidebar
      publishHTML(target: [
        reportDir: 'reports',
        reportFiles: 'report.html',
        reportName: 'Pytest HTML Report',
        keepAll: true,
        alwaysLinkToLastBuild: true,
        allowMissing: true
      ])

      // keep artifacts
      archiveArtifacts artifacts: 'reports\\**/*, screenshots\\**/*', fingerprint: true, onlyIfSuccessful: false
    }
  }
}
