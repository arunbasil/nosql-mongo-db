pipeline {
    agent any

    stages {
        stage('Setup') {
            steps {
                sh 'pip install -r requirements.txt'
                sh 'pip install pytest pytest-html'
                // Ensure helper dependencies are present
                sh 'pip install pymongo faker' 
            }
        }
        
        stage('Infrastructure') {
            steps {
                // Start MongoDB
                sh 'docker-compose up -d'
                // Wait for it to be ready (naive wait, or use wait-for-it)
                sleep 10
            }
        }

        stage('Data Load') {
            steps {
                // Initialize DB with static seed data
                sh 'python3 scripts/load_test_data.py'
            }
        }
        
        stage('Test') {
            steps {
                // Run tests and generate JUnit XML report

                sh 'pytest tests/ -v --junitxml=reports/results.xml'
            }
        }
    }
    
    post {
        always {
            // Archive the JUnit reports so Jenkins can verify pass/fail rates
            junit 'reports/results.xml'
        }
    }
}
