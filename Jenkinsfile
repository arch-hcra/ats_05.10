pipeline {
  agent any
  parameters {
    string(name: 'BRANCH', defaultValue: 'dev', description: 'Git branch to build')
    string(name: 'DEPLOYMENT_NAME', defaultValue: 'app-flask', description: 'Kubernetes deployment name')
    string(name: 'NAMESPACE', defaultValue: 'default', description: 'Kubernetes namespace')
  }
  environment {
    GHCR_TOKEN = credentials('docker-ghcr-credentials')
    REPO = 'ghcr.io/arch-hcra/ats_05.10'
  }
  stages {
    stage('Checkout') {
      steps {
        git url: 'https://github.com/arch-hcra/ats_05.10.git', credentialsId: 'github-pat', branch: "${params.BRANCH}"
        script {
          env.GIT_COMMIT = sh(returnStdout: true, script: 'git rev-parse --short HEAD').trim()
        }
      }
    }
    stage('Build & Push') {
      steps {
        script {
          def tag =  env.GIT_COMMIT
          env.IMAGE_TAG = tag
          sh "docker build -t ${REPO}:${tag} ."
          withDockerRegistry([credentialsId: 'docker-ghcr-credentials', url: 'https://ghcr.io']) {
            sh "docker push ${REPO}:${tag}"
          }
        }
      }
    }
    stage('Deploy') {
      steps {
        withKubeConfig([credentialsId: 'kubeconfig-vps']) {
          script {
            def imageTag = env.IMAGE_TAG
            def depName = params.DEPLOYMENT_NAME
            def namespace = params.NAMESPACE

            sh "kubectl set image deployment/${depName} ${depName}=${REPO}:${imageTag} -n ${namespace}"
            sh "kubectl rollout status deployment/${depName} -n ${namespace} --timeout=300s"

            sleep(time: 60, unit: 'SECONDS')
          }
        }
      }
    }
    stage('Check-pod') {
      steps {
        withKubeConfig([credentialsId: 'kubeconfig-vps']) {

          script {

            def depName = params.DEPLOYMENT_NAME
            def namespace = params.NAMESPACE
            def pods = sh(script: "kubectl get pods -l app=${depName} -n ${namespace} --no-headers", returnStdout: true).trim()
            if (pods.contains('Running')) {
                echo "Pod its run!"
            } else {
                error("NO running pod its down : kubectl logs -l app=${depName} -n ${namespace}")
            }
            }
          }
        }
      }
  }
}

