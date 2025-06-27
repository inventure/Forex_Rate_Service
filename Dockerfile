# Stage 1: builder
ARG DOCKER_REPO_URL=tala-tala-dockerhub.jfrog.io
FROM ${DOCKER_REPO_URL}/python:3.9-buster AS builder

RUN apt-get update && apt-get -y upgrade && \
    apt-get -y install gcc libcurl4-openssl-dev build-essential && \
    mkdir /app && \
    python -m pip install --upgrade pip

COPY ./ /app/
WORKDIR /app

# Stage 2: Final image
FROM ${DOCKER_REPO_URL}/python:3.9-buster
ARG WORKDIR=/app
ARG CONTAINER_USER_NAME=app
ARG CONTAINER_USER_ID=10001
ARG JFROG_USERNAME
ARG JFROG_PASSWORD

WORKDIR ${WORKDIR}

COPY --chown=$USER:$GROUPNAME --from=builder /app /app/

# Set PATH for user-level pip installs
ENV PATH="$PATH:/home/$USER/.local/bin"

RUN export PIP_INDEX_URL=https://${JFROG_USERNAME}:${JFROG_PASSWORD}@tala.jfrog.io/artifactory/api/pypi/packages-pypi-virtual/simple \
    && pip install --upgrade pip \
    && pip install -r ${WORKDIR}/requirements.txt || exit 1 \
    && unset PIP_INDEX_URL

RUN addgroup --system $CONTAINER_USER_NAME && adduser --system --group $CONTAINER_USER_NAME --uid "$CONTAINER_USER_ID"
RUN chown -R $CONTAINER_USER_NAME:$CONTAINER_USER_NAME ${WORKDIR}

USER $CONTAINER_USER_ID

EXPOSE 8080

ENTRYPOINT ["/app/entrypoint.sh"]
