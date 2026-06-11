import com.cloudbees.plugins.credentials.CredentialsScope
import com.cloudbees.plugins.credentials.SystemCredentialsProvider
import com.cloudbees.plugins.credentials.domains.Domain
import hudson.model.Node
import hudson.model.User
import hudson.security.AuthorizationStrategy
import hudson.security.SecurityRealm
import hudson.slaves.DumbSlave
import hudson.slaves.JNLPLauncher
import hudson.slaves.RetentionStrategy
import hudson.util.Secret
import jenkins.model.Jenkins
import org.jenkinsci.plugins.plaincredentials.impl.StringCredentialsImpl
import org.jenkinsci.plugins.workflow.cps.CpsFlowDefinition
import org.jenkinsci.plugins.workflow.job.WorkflowJob

def jenkins = Jenkins.get()
jenkins.setSecurityRealm(SecurityRealm.NO_AUTHENTICATION)
jenkins.setAuthorizationStrategy(AuthorizationStrategy.UNSECURED)

def agentName = 'windows-validation-agent'
if (jenkins.getNode(agentName) == null) {
	def agent = new DumbSlave(
		agentName,
		'Windows validation agent',
		'C:\\Users\\emanu\\VSCode Projects\\Rocket.Chat\\.runtime\\jenkins-agent',
		'1',
		Node.Mode.EXCLUSIVE,
		'windows-validation',
		new JNLPLauncher(true),
		new RetentionStrategy.Always(),
		[]
	)
	jenkins.addNode(agent)
}

def sonarToken = System.getenv('JENKINS_SONAR_TOKEN')
if (sonarToken) {
	def store = SystemCredentialsProvider.getInstance().getStore()
	def existing = store.getCredentials(Domain.global()).find { it.id == 'sonar-token' }
	if (existing) {
		store.removeCredentials(Domain.global(), existing)
	}
	store.addCredentials(
		Domain.global(),
		new StringCredentialsImpl(
			CredentialsScope.GLOBAL,
			'sonar-token',
			'SonarQube token for Rocket.Chat validation',
			Secret.fromString(sonarToken)
		)
	)
}

def pipelineFile = new File('/workspace/Jenkinsfile.validation')
if (pipelineFile.exists()) {
	def job = jenkins.getItem('rocketchat-transcript-validation')
	if (job == null) {
		job = jenkins.createProject(WorkflowJob, 'rocketchat-transcript-validation')
	}
	job.setDefinition(new CpsFlowDefinition(pipelineFile.text, true))
	job.save()
}

jenkins.save()

def computer = jenkins.getComputer(agentName)
if (computer != null) {
	new File('/var/jenkins_home/windows-agent-secret').text = computer.getJnlpMac()
}
