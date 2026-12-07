from kubernetes import client, config
from neo4j import GraphDatabase

# --- Connect to Neo4j ---
NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "sentinelgraph123"

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

def clear_database(tx):
    tx.run("MATCH (n) DETACH DELETE n")

def create_pod(tx, pod_name, namespace, sa_name):
    tx.run(
        """
        MERGE (p:Pod {name: $pod_name, namespace: $namespace})
        MERGE (sa:ServiceAccount {name: $sa_name, namespace: $namespace})
        MERGE (p)-[:RUNS_AS]->(sa)
        """,
        pod_name=pod_name, namespace=namespace, sa_name=sa_name
    )

def create_role_binding(tx, sa_name, namespace, role_name):
    tx.run(
        """
        MERGE (sa:ServiceAccount {name: $sa_name, namespace: $namespace})
        MERGE (r:Role {name: $role_name, namespace: $namespace})
        MERGE (sa)-[:BOUND_TO]->(r)
        """,
        sa_name=sa_name, namespace=namespace, role_name=role_name
    )

def create_role_permissions(tx, role_name, namespace, resource, verb):
    tx.run(
        """
        MERGE (r:Role {name: $role_name, namespace: $namespace})
        MERGE (res:Resource {name: $resource})
        MERGE (r)-[:CAN_PERFORM {verb: $verb}]->(res)
        """,
        role_name=role_name, namespace=namespace, resource=resource, verb=verb
    )

# --- Load Kubernetes data ---
config.load_kube_config()
v1 = client.CoreV1Api()
rbac = client.RbacAuthorizationV1Api()

with driver.session() as session:
    print("Clearing existing graph data...")
    session.execute_write(clear_database)

    print("Loading Pods and ServiceAccounts...")
    pods = v1.list_pod_for_all_namespaces()
    for pod in pods.items:
        if pod.spec.service_account_name:
            session.execute_write(
                create_pod, pod.metadata.name, pod.metadata.namespace, pod.spec.service_account_name
            )

    print("Loading RoleBindings...")
    bindings = rbac.list_role_binding_for_all_namespaces()
    for rb in bindings.items:
        for subject in (rb.subjects or []):
            if subject.kind == "ServiceAccount":
                session.execute_write(
                    create_role_binding, subject.name, rb.metadata.namespace, rb.role_ref.name
                )

    print("Loading Role permissions...")
    roles = rbac.list_role_for_all_namespaces()
    for role in roles.items:
        for rule in role.rules:
            for resource in (rule.resources or []):
                for verb in (rule.verbs or []):
                    session.execute_write(
                        create_role_permissions, role.metadata.name, role.metadata.namespace, resource, verb
                    )

print("\n✅ Graph loaded successfully! Open http://localhost:7474 to view it.")
driver.close()