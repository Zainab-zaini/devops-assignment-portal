pipeline {
    agent {
        label 'fa23-bai-036-linux-agent'
    }

    options {
        timestamps()
    }

    triggers {
        pollSCM('H/5 * * * *')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Environment Check') {
            steps {
                echo "Job: ${env.JOB_NAME}"
                echo "Build: ${env.BUILD_NUMBER}"
                echo "Agent: ${env.NODE_NAME}"
                sh 'hostname'
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 --version
                    python3 -m venv .venv
                    .venv/bin/python -m pip install --upgrade pip
                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE') {
                    sh '''
                        .venv/bin/python -m pytest -v \
                          --json-report \
                          --json-report-file=test-results.json \
                          --junitxml=test-results.xml
                    '''
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '.venv/bin/python scripts/make_report.py test-results.json'
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'test-results.json,test-results.xml,report.json',
                    allowEmptyArchive: true
            }
        }

        stage('Send Report') {
            steps {
                withCredentials([
                    string(
                        credentialsId: 'report-receiver-token',
                        variable: 'REPORT_TOKEN'
                    )
                ]) {
                    sh '.venv/bin/python scripts/send_report.py report.json'
                }
            }
        }
    }

    post {
        always {
            junit testResults: 'test-results.xml', allowEmptyResults: true
        }
    }
}