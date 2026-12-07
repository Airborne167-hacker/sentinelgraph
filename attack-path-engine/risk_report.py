from neo4j import GraphDatabase

NEO4J_URI = "bolt://localhost:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "sentinelgraph123"

driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

# Query: find every Pod that can delete sensitive resources
RISKY_QUERY = """
MATCH (p:Pod)-[:RUNS_AS]->(sa:ServiceAccount)-[:BOUND_TO]->(r:Role)-[c:CAN_PERFORM]->(res:Resource)
WHERE c.verb IN ["delete", "create", "update"]
  AND res.name IN ["secrets", "pods", "configmaps"]
RETURN p.name AS pod, sa.name AS service_account, r.name AS role, 
       res.name AS resource, c.verb AS action
"""

def run_risk_report(tx):
    result = tx.run(RISKY_QUERY)
    return list(result)

with driver.session() as session:
    findings = session.execute_read(run_risk_report)

print("=" * 70)
print("SENTINELGRAPH — CRITICAL ATTACK PATH REPORT")
print("=" * 70)

if not findings:
    print("No critical attack paths found.")
else:
    for i, record in enumerate(findings, 1):
        print(f"\n[FINDING #{i}] SEVERITY: HIGH")
        print(f"  Pod:             {record['pod']}")
        print(f"  Service Account: {record['service_account']}")
        print(f"  Role:            {record['role']}")
        print(f"  Can '{record['action']}' on resource: {record['resource']}")
        print(f"  Risk: If this pod is compromised, attacker can {record['action']} {record['resource']} cluster-wide.")

print("\n" + "=" * 70)
print(f"Total critical findings: {len(findings)}")
print("=" * 70)

driver.close()