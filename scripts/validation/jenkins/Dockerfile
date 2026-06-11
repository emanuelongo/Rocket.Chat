FROM node:22.22.3-bookworm AS node-runtime
FROM jenkins/jenkins:lts-jdk21

USER root
COPY --from=node-runtime /usr/local/bin/node /usr/local/bin/node
COPY --from=node-runtime /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
	&& ln -s /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx

USER jenkins
RUN jenkins-plugin-cli --plugins \
	workflow-aggregator \
	credentials-binding \
	plain-credentials \
	pipeline-stage-view

COPY scripts/validation/jenkins/init.groovy.d/ /usr/share/jenkins/ref/init.groovy.d/
