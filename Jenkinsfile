/*
Jenkinsfile
-----------
CI pipeline for BrowserStack Tech Challenge.
- Uses Windows agent
- Creates Python venv
- Installs requirements
- Runs pytest in parallel across 3 targets
- Publishes JUnit + archives HTML report
*/

pipeline {
  agent any

  environment {
    // BrowserStack Automate credentials from Jenkins (Kind: "Username with password")
    BS = credentials('browserstack-creds') // exposes BS_USR / BS_PSW
    PYTHONUNBUFFERED = '1'
  }

  options { timestamps() }

  stages {
    stage('Checkout') {
      steps { checkout scm }
    }

    stage('Set up Python venv') {
      steps {
        // Windows-style commands
        bat 'python -m venv .venv'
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
          "BSTACK_DEMO_USERNAME=demouser",
          "BSTACK_DEMO_PASSWORD=testingisfun99"
        ]) {
          bat '.venv\\Scripts\\pytest -v -n 3 --junitxml=reports\\junit.xml --html=reports\\report.html --self-contained-html'
        }
      }
    }
  }

  post {
    always {
      junit 'reports\\junit.xml'
      archiveArtifacts artifacts: 'reports\\**/*, screenshots\\**/*', fingerprint: true, onlyIfSuccessful: false
    }
  }
}
