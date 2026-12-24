#!/usr/bin/env bash
set -euo pipefail
NAMESPACE="${NAMESPACE:-sim}"
RELEASE="${RELEASE:-sim}"
TAG="${TAG:-1.0}"
docker build -t "sim-api:$TAG" api
docker build -t "sim-worker:$TAG" simulator
kind load docker-image "sim-api:$TAG" --name "${KIND_CLUSTER:-sim}"
kind load docker-image "sim-worker:$TAG" --name "${KIND_CLUSTER:-sim}"
helm upgrade --install "$RELEASE" k8s/simplatform --namespace "$NAMESPACE" --create-namespace --set api.image="sim-api:$TAG" --set worker.image="sim-worker:$TAG"
