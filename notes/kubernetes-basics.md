---
tags: [devops, containers]
---
# Kubernetes basics

## Objects I keep forgetting

A **pod** is one or more containers sharing a network namespace. A
**deployment** keeps N replicas of a pod running and handles rolling updates.
A **service** gives a stable virtual IP and DNS name in front of changing pods.

## kubectl

- `kubectl get pods -n staging` lists pods in a namespace.
- `kubectl describe pod <name>` shows events, which is where image pull
  errors and failed probes show up.
- `kubectl logs -f <pod> -c <container>` follows logs of one container.
- `kubectl rollout undo deployment/api` goes back to the previous revision.
- `kubectl port-forward svc/api 8080:80` to poke at a service from the laptop.

## Debugging CrashLoopBackOff

Look at `kubectl logs --previous` first, the current container may have no
output yet. Common causes: wrong env var, missing config map, a liveness probe
that fires before the app finishes starting.
