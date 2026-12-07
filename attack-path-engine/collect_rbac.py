from kubernetes import client, config

# Load local kubeconfig (minikube's config)
config.load_kube_config()

v1 = client.CoreV1Api()
rbac = client.RbacAuthorizationV1Api()

print("=== Service Accounts ===")
service_accounts = v1.list_service_account_for_all_namespaces()
for sa in service_accounts.items:
    print(f"Namespace: {sa.metadata.namespace} | ServiceAccount: {sa.metadata.name}")

print("\n=== Roles ===")
roles = rbac.list_role_for_all_namespaces()
for role in roles.items:
    print(f"Namespace: {role.metadata.namespace} | Role: {role.metadata.name}")
    for rule in role.rules:
        print(f"   Resources: {rule.resources} | Verbs: {rule.verbs}")

print("\n=== RoleBindings ===")
bindings = rbac.list_role_binding_for_all_namespaces()
for rb in bindings.items:
    subjects = [s.name for s in (rb.subjects or [])]
    print(f"Namespace: {rb.metadata.namespace} | Binding: {rb.metadata.name} | Bound to: {subjects} | Role: {rb.role_ref.name}")

print("\n=== Pods and their ServiceAccounts ===")
pods = v1.list_pod_for_all_namespaces()
for pod in pods.items:
    print(f"Pod: {pod.metadata.name} | Namespace: {pod.metadata.namespace} | ServiceAccount: {pod.spec.service_account_name}")