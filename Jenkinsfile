pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        ENVIRONMENT = 'production'
        JWT_SECRET = 'jenkins-ci-only-secret-value-please-replace-this'
        POSTGRES_PASSWORD = 'jenkins-ci-only-postgres-password'
        IMAGE_NAME = 'ghcr.io/etay1272/auth-api'
    }

    stages {
        stage('Install and check') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install --upgrade pip
                    .venv/bin/pip install -e '.[dev]'
                    .venv/bin/ruff check app tests alembic
                    .venv/bin/pytest -q --junitxml=junit.xml
                '''
            }
        }

        stage('Compose smoke test') {
            steps {
                sh '''
                    docker compose config --quiet
                    docker compose up --build -d
                    for attempt in $(seq 1 30); do
                      if curl --fail --silent http://127.0.0.1:8000/health; then
                        exit 0
                      fi
                      sleep 2
                    done
                    docker compose logs api
                    exit 1
                '''
            }
        }

        stage('Publish image to GHCR') {
            when {
                branch 'main'
            }
            steps {
                withCredentials([usernamePassword(
                    credentialsId: 'ghcr-packages',
                    usernameVariable: 'GHCR_USERNAME',
                    passwordVariable: 'GHCR_TOKEN'
                )]) {
                    sh '''
                        set +x
                        echo "$GHCR_TOKEN" | docker login ghcr.io \
                          --username "$GHCR_USERNAME" --password-stdin
                        docker buildx build \
                          --platform linux/amd64,linux/arm64 \
                          --tag "$IMAGE_NAME:latest" \
                          --tag "$IMAGE_NAME:jenkins-$BUILD_NUMBER" \
                          --push .
                        docker logout ghcr.io
                    '''
                }
            }
        }
    }

    post {
        always {
            sh 'docker compose down --remove-orphans || true'
            junit testResults: 'junit.xml', allowEmptyResults: true
        }
    }
}
