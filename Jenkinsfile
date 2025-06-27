#!groovy
@Library('atlas_shared')

SERVICE = "<app-name>"
HELM_CHART_VERSION = "0.2.5"
HELM_RELEASE_NAME = "atlas-${SERVICE}"

LIBRARY_NAME = "tala_atlas_${SERVICE}"
LIB_VERSION = "${env.BRANCH_NAME}"
if (LIB_VERSION != null) {
  LIB_VERSION = LIB_VERSION.replaceFirst("/release-v/", "")
}

RANDOM_BUILD_NUMBER = System.currentTimeMillis().toString()

def compileReleaseLibrary(){
  sh "python setup.py bdist_wheel --version ${LIB_VERSION} --dist-dir=dist/"
}

def deployReleaseLibrary(){
  sh """
    | python -m twine upload --repository-url https://tala.jfrog.io/tala/api/pypi/packages-pypi-local dist/*.whl --username $JFROG_ARTIFACTORY_CREDENTIALS_USR --password $JFROG_ARTIFACTORY_CREDENTIALS_PSW
  """.stripMargin()
}

def getDeploymentTag(String environment, String gitCommit) {
  return "${BRANCH_NAME}-${GIT_COMMIT.take(10)}"
}

def jfrogApp(String component){
  env.SERVICE_NAME = (component)
  env.PublishedBuildNumber = "${RANDOM_BUILD_NUMBER}"
  sh """
  | jf c add --overwrite=true cli --xray-url ${JFROG_XRAY_URL} --url ${JFROG_URL} --user ${JFROG_USERNAME} --password ${JFROG_PASSWORD} --interactive=false
  | jf pip-config --repo-resolve=packages-pypi-virtual
  | jf pip install --no-cache-dir  . --build-name=${component} --build-number=${RANDOM_BUILD_NUMBER} --module=${component}
  | jf rt u dist/ packages-pypi-virtual/ --build-name=${component} --build-number=${RANDOM_BUILD_NUMBER} --module=${component}
  | jf rt bce ${component} ${RANDOM_BUILD_NUMBER}
  | jf rt bp ${component} ${RANDOM_BUILD_NUMBER}
  | echo published buildNumber is: ${RANDOM_BUILD_NUMBER}
  """.stripMargin()
  get_build_number()
}

def _callBuildAndPush(String registryId, String deploymentTag, String imageName, String dockerContext=".") {
  String repoName = "${registryId}/${imageName}"
  String dockerfileName = "Dockerfile"
  String dockerfilePath = dockerContext // "${dockerContext}/${dockerfileName}"
  String platform = "linux/amd64"
  Boolean pushToRemote = true

  build_push_image(
    repoName,
    deploymentTag,
    [
      "artifactory_user": JFROG_ARTIFACTORY_CREDENTIALS_USR,
      "artifactory_password": JFROG_ARTIFACTORY_CREDENTIALS_PSW,
      "JFROG_USERNAME": "${JFROG_ARTIFACTORY_CREDENTIALS_USR}",
      "JFROG_PASSWORD":"${JFROG_ARTIFACTORY_CREDENTIALS_PSW}"
    ],
    dockerfilePath,
    dockerfileName,
    dockerContext,
    platform,
    pushToRemote
  )
}

def pod = libraryResource 'podtemplates/defaultTemplate.yaml'
def build_label = "build-${SERVICE}-${BUILD_NUMBER}"
def helm_runner  = "${KUBECTL_HELM_RUNNER}"
def terraform14 = "${TERRAFORM_14_RUNNER}"
def toolsImage  = "${JENKINS_SLAVE}"
def pythonImage  = "004384079765.dkr.ecr.us-west-2.amazonaws.com/devops/python3-runner:release-v7a6f4af8ae"
def cortexImage = "cortexapp/deployer:0.2"

def labelsAndAnnotations  = [
    [   labelName: "some_label", labelValue : build_label ],
    [   labelName: "jenkins-build", labelValue: "build-${SERVICE}" ]
]
def imageNamesAndReleases = [
    [   containerName: "tools", containerRelease : toolsImage ],
    [   containerName: "python", containerRelease: pythonImage ],
    [   containerName: "deploy-mx", containerRelease: helm_runner ],
    [   containerName: "terraform-mx", containerRelease: terraform14 ],
    [   containerName: "cortex", containerRelease: cortexImage ]
]

def template_vars = [
    'labelsData' : labelsAndAnnotations,
    'mapData' : imageNamesAndReleases
]
podspec = renderTemplate(pod, template_vars)

pipeline {
	agent {
		kubernetes {
			label "build-${SERVICE}-${BUILD_NUMBER}"
			defaultContainer "jnlp"
			yaml podspec
		}
	}

	environment {
		GITHUB_ACCESS_TOKEN            = credentials('3ba79c7b-80de-4765-9f6c-959d0c83c492')
		GITHUB_COMMON_CREDS            = credentials('b14ed09f-ca8d-4fa9-853b-8c2e0288d438')
		ARGOCD_CREDENTIALS 			   = credentials('71e4260a-0b8c-4f74-b2d2-25b49677597a')
		JFROG_ARTIFACTORY_CREDENTIALS  = credentials('55bdcd8c-e944-41dc-a5cc-9c3aa5616bdc')
		JFROG_USERNAME                = "${JFROG_ARTIFACTORY_CREDENTIALS_USR}"
		JFROG_PASSWORD                = "${JFROG_ARTIFACTORY_CREDENTIALS_PSW}"
		DEPLOYMENT_ENVIRONMENT        = get_terragrunt_env(env.BRANCH_NAME)
		JFROG_XRAY_URL                = "https://tala.jfrog.io/xray"
		JFROG_URL                     = "https://tala.jfrog.io"
		SERVICE_NAME                  = "${SERVICE}"
		KNOWN_XRAY_VIOLATION_COUNT    = 2
		DOCKER_CONFIG 				  = "/tmp/ecr-config"
		JENKINS_CREDENTIALS 		  = credentials('jenkins_user_token')
		CORTEX_TAG    				  = "${SERVICE}-service"
		CORTEX_API_TOKEN 			  = credentials('CORTEX_API_TOKEN')
		UNIT_TEST_LINE_RATE 		  = "-1.0"
		UNIT_TEST_BRANCH_RATE 		  = "-1.0"
	}

    stages {

        stage('Clean Setup') {
            steps {
                abort_old_builds()
                println("Aborting of old builds has finished")
                script {
                    env.DEPLOYMENT_TAG = getDeploymentTag(DEPLOYMENT_ENVIRONMENT, GIT_COMMIT)
                }
            }
        }

        stage("Checkout SCM") {
			 steps {
			   println("Completed SCM Checkout")
			   checkout scm
			 }
		}

		stage('Run Unit tests') {
            when {
            	anyOf {
					branch 'master'
					branch 'develop'
					branch 'PR-*'
					branch 'release-*'
				}
            }
            steps {
                container('python') {
                	sh "pip install -r requirements-test.txt"
                    sh "pytest -vv --cov=app --cov-report=xml:coverage.xml tests/unit_tests --cov-branch"
                    script {
                        sh "apt-get update && apt-get install -y libxml2-utils || true"
                        UNIT_TEST_LINE_RATE = sh(
                            script: 'xmllint --xpath "//coverage/@line-rate" coverage.xml | cut -d\\" -f2',
                            returnStdout: true
                        ).trim()
                        UNIT_TEST_BRANCH_RATE = sh(
                            script: 'xmllint --xpath "//coverage/@branch-rate" coverage.xml | cut -d\\" -f2',
                            returnStdout: true
                        ).trim()
                        echo "Unit Test Coverage - Line Rate: ${UNIT_TEST_LINE_RATE}, Branch Rate: ${UNIT_TEST_BRANCH_RATE}"
                    }
                }
            }
        }

        stage('Build and deploy to JFrog X-Ray Artifact.') {
            when {
                anyOf {
                    branch 'release-*'
                }
            }
          steps{
            container('python'){
                compileReleaseLibrary()
                deployReleaseLibrary()
                jfrogApp("${SERVICE}")
                sh "rm -rf dist/ build/ ${SERVICE}.egg-info/"
            }
          }
        }

        stage('Validate Jfrog Xray scan') {
            when {
                anyOf {
                    branch 'release-*'
                }
            }
            steps {
                jfrog_xray()
            }
        }

        stage('Login And check ECR REPO') {
            steps {
                container('tools') {
                    ecr_login()
                    ecr_repo_check("${SERVICE}")
                }
            }
        }

        stage('Push Docker image to ECR') {
            when {
                anyOf {
                    branch 'master'
                    branch 'develop'
                    branch 'PR-*'
                    branch 'release-*'
                }
            }
            steps{
                container('deploy-mx') {
                    checkout scm
                    _callBuildAndPush(
                    	"004384079765.dkr.ecr.us-west-2.amazonaws.com",
                    	DEPLOYMENT_TAG,
                    	"${SERVICE}"
                    )
                }
            }
        }

        stage('Run Terragrunt Plan/Apply') {
            parallel {
                stage('MX') {
                    steps('Terragrunt Apply in MX') {
                        container('terraform-mx') {
                        	run_terragrunt_all("terraform/mx/", "dist/mx/", env.BRANCH_NAME, "mx", "us-west-2")
                        }
                    }
                }
            }
        }

        stage('Deploy Service') {
            parallel {
                stage('Deploy Service in MX ') {
                    steps {
                        container('deploy-mx') {
                            catchError(buildResult: 'SUCCESS', stageResult: 'FAILURE') {
                                dir("$WORKSPACE-mx") {
                                    deploy_service("${SERVICE}", "${HELM_CHART_VERSION}", "mx")
                                }
                            }
                        }
                    }
                }
            }
        }

        stage('Generate Mexico Kubernetes Manifest') {
            when {
                allOf {
                    expression { env.TAG_NAME ==~ /release-v\d+.\d+.\d+/ }
                }
            }
            steps {
                container('deploy-mx') {
                    production_release_template_generator("${SERVICE}","${HELM_CHART_VERSION}","${HELM_RELEASE_NAME}","mx","prod")
                }
            }
        }

        stage('Merge release branch') {
            when {
                expression {
                    env.BRANCH_NAME ==~ /release-\d+.\d+.\d+/
                }
            }
            steps {
                container('tools') {
                    merge_release_branch("${SERVICE}")
                }
            }
        }

        stage('Realign Develop') {
            when {
                expression {
                    env.BRANCH_NAME == "master"
                }
            }
            steps {
                container('tools') {
                    realign_develop("${SERVICE}")
                }
            }
        }
    }

    post {
		success {
    		cortex_build_results("success", UNIT_TEST_LINE_RATE, UNIT_TEST_BRANCH_RATE)
    	}
    	failure {
    		cortex_build_results("failure", UNIT_TEST_LINE_RATE, UNIT_TEST_BRANCH_RATE)
    	}
    }
}
