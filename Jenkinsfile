pipeline {
    agent any

    environment {
        APP_IMAGE       = "focusflow-app"
        SELENIUM_IMAGE  = "focusflow-selenium"
        DOCKER_NETWORK  = "focusflow-net"
        DB_CONTAINER    = "focusflow-db"
        APP_CONTAINER   = "focusflow-app"
        APP_PORT        = "3000"
        MONGODB_URI     = "mongodb://focusflow-db:27017/nextappdb"
        REPORT_DIR      = "test-results"
        EMAIL_RECIPIENT = "quraishaazam@gmail.com"
    }

    stages {
        stage('Stage 1: Code Linting') {
            steps {
                checkout scm
                sh '''
                    set -e
                    npm ci
                    mkdir -p "${REPORT_DIR}"
                    npm run lint 2>&1 | tee "${REPORT_DIR}/lint-report.txt"
                '''
            }
            post {
                always {
                    archiveArtifacts artifacts: "${REPORT_DIR}/lint-report.txt", allowEmptyArchive: true
                }
            }
        }

        stage('Stage 2: Code Build') {
            steps {
                sh '''
                    set -e
                    npm ci
                    npm run build
                '''
            }
        }

        stage('Stage 3: Containerized Deployment') {
            steps {
                sh '''
                    set -e
                    # Create shared Docker network for app <-> database communication
                    docker network inspect "${DOCKER_NETWORK}" >/dev/null 2>&1 || docker network create "${DOCKER_NETWORK}"

                    # Remove previous containers if running
                    docker rm -f "${APP_CONTAINER}" "${DB_CONTAINER}" >/dev/null 2>&1 || true

                    # Deploy MongoDB Database Server in a separate container
                    docker run -d \
                        --name "${DB_CONTAINER}" \
                        --network "${DOCKER_NETWORK}" \
                        -p 27017:27017 \
                        mongo:7

                    # Wait for MongoDB to accept connections
                    for i in $(seq 1 30); do
                        if docker exec "${DB_CONTAINER}" mongosh --eval "db.adminCommand('ping')" >/dev/null 2>&1; then
                            echo "MongoDB is ready."
                            break
                        fi
                        echo "Waiting for MongoDB... ($i/30)"
                        sleep 2
                    done

                    # Build and deploy FocusFlow web application container
                    docker build -t "${APP_IMAGE}:${BUILD_NUMBER}" -t "${APP_IMAGE}:latest" .
                    docker run -d \
                        --name "${APP_CONTAINER}" \
                        --network "${DOCKER_NETWORK}" \
                        -p "${APP_PORT}:8080" \
                        -e MONGODB_URI="${MONGODB_URI}" \
                        "${APP_IMAGE}:latest"

                    # Verify application is accessible through its designated port
                    for i in $(seq 1 30); do
                        if curl -fsS "http://localhost:${APP_PORT}" >/dev/null 2>&1; then
                            echo "FocusFlow application is accessible on port ${APP_PORT}."
                            break
                        fi
                        echo "Waiting for FocusFlow app... ($i/30)"
                        sleep 2
                    done
                    curl -fI "http://localhost:${APP_PORT}"
                '''
            }
        }

        stage('Stage 4: Containerized Selenium Testing') {
            steps {
                sh '''
                    set -e
                    mkdir -p "${REPORT_DIR}"
                    rm -f "${REPORT_DIR}/report.xml"

                    # Build separate Docker image for Selenium tests
                    docker build -f Dockerfile.selenium -t "${SELENIUM_IMAGE}:${BUILD_NUMBER}" -t "${SELENIUM_IMAGE}:latest" .

                    # Run Selenium tests inside container against deployed web app
                    docker run --rm \
                        --network "${DOCKER_NETWORK}" \
                        -e BASE_URL="http://${APP_CONTAINER}:8080" \
                        -v "${WORKSPACE}/${REPORT_DIR}:/app/test-results" \
                        "${SELENIUM_IMAGE}:latest"
                '''
            }
            post {
                always {
                    junit allowEmptyResults: true, testResults: "${REPORT_DIR}/report.xml"
                    archiveArtifacts artifacts: "${REPORT_DIR}/report.xml", allowEmptyArchive: true
                }
            }
        }
    }

    post {
        always {
            script {
                def buildStatus = currentBuild.currentResult ?: 'SUCCESS'
                emailext(
                    to: "${env.EMAIL_RECIPIENT}",
                    subject: "[Jenkins] ${env.JOB_NAME} #${env.BUILD_NUMBER} - ${buildStatus}",
                    body: """
                        <h2>FocusFlow CI/CD Pipeline Execution Report</h2>
                        <p><strong>Build Number:</strong> #${env.BUILD_NUMBER}</p>
                        <p><strong>Pipeline Status:</strong> ${buildStatus}</p>
                        <p><strong>Jenkins Build URL:</strong> <a href="${env.BUILD_URL}">${env.BUILD_URL}</a></p>
                        <p>The JUnit XML Selenium test execution report (<code>report.xml</code>) is attached.</p>
                    """,
                    mimeType: 'text/html',
                    attachmentsPattern: "${env.REPORT_DIR}/report.xml"
                )
            }
        }
    }
}
