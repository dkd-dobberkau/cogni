"""Basic usage example for Cogni semantic CMS."""

import asyncio
from datetime import datetime

from cogni import (
    SemanticRepository,
    MLPolicyEngine, 
    MCPInterface,
    AnalyticsEngine,
    ContentModel,
    SemanticField,
    OperationContext
)


async def main():
    """Demonstrate basic Cogni functionality."""
    print("🚀 Cogni Basic Usage Example")
    print("=" * 40)
    
    # Initialize components
    print("1. Initializing components...")
    repository = SemanticRepository("./example_data")
    policy_engine = MLPolicyEngine(repository)
    analytics_engine = AnalyticsEngine(repository, policy_engine)
    mcp_interface = MCPInterface(repository, policy_engine)
    
    # Create a content model
    print("\n2. Creating content model...")
    person_model = ContentModel(
        name="persons",
        version="1.0",
        fields=[
            SemanticField(
                name="id",
                data_type="string",
                semantic_type="unique_identifier",
                privacy_level="internal",
                business_rules=["required", "unique"],
                description="Person ID"
            ),
            SemanticField(
                name="name", 
                data_type="string",
                semantic_type="personal_identifier",
                privacy_level="sensitive",
                business_rules=["required"],
                description="Full name"
            ),
            SemanticField(
                name="email",
                data_type="string",
                semantic_type="contact_information", 
                privacy_level="sensitive",
                business_rules=["unique"],
                validation_patterns=["email_format"],
                description="Email address"
            ),
            SemanticField(
                name="department",
                data_type="string",
                semantic_type="organizational_data",
                privacy_level="internal", 
                business_rules=[],
                description="Department name"
            )
        ],
        relationships={},
        governance_rules={"retention_period": "7_years"},
        created_at=datetime.now(),
        updated_at=datetime.now()
    )
    
    # Register the model
    schema = repository.register_content_model(person_model)
    print(f"   ✅ Model registered with {len(schema)} fields")
    
    # Write some example data
    print("\n3. Writing example data...")
    sample_data = [
        {
            "id": "emp001",
            "name": "Alice Johnson", 
            "email": "alice@company.com",
            "department": "Engineering"
        },
        {
            "id": "emp002",
            "name": "Bob Smith",
            "email": "bob@company.com", 
            "department": "Marketing"
        },
        {
            "id": "emp003",
            "name": "Carol Davis",
            "email": "carol@company.com",
            "department": "Engineering"
        }
    ]
    
    # Check policy before writing
    context = OperationContext(
        user_id="admin",
        operation="write",
        resource="persons",
        data={"records": len(sample_data)}
    )
    
    decision = await policy_engine.evaluate_operation(context)
    print(f"   Policy decision: {decision.allowed} (confidence: {decision.confidence})")
    
    if decision.allowed:
        repository.write_data("persons", sample_data)
        print(f"   ✅ Wrote {len(sample_data)} records")
    else:
        print(f"   ❌ Policy denied: {decision.explanation}")
        return
    
    # Query the data
    print("\n4. Querying data...")
    
    # Basic query
    result = repository.query("SELECT * FROM persons")
    print(f"   📊 Total records: {len(result)}")
    
    # Query through MCP interface (with governance)
    mcp_result = await mcp_interface.execute_capability(
        "query_semantic_data",
        {"query": "SELECT department, COUNT(*) as count FROM persons GROUP BY department"},
        "admin"
    )
    print(f"   📈 Department counts: {mcp_result['data']}")
    
    # Get semantic metadata
    print("\n5. Exploring semantic metadata...")
    metadata = await mcp_interface.execute_capability(
        "get_semantic_metadata",
        {"content_model": "persons"},
        "admin"
    )
    
    print(f"   🏷️  Fields by privacy level:")
    for level, fields in metadata["semantic_analysis"]["fields_by_privacy_level"].items():
        print(f"      {level}: {fields}")
    
    # Test policy with sensitive data access
    print("\n6. Testing policy enforcement...")
    sensitive_context = OperationContext(
        user_id="guest_user",
        operation="read", 
        resource="persons",
        data={"email": "alice@company.com"}  # Accessing sensitive field
    )
    
    sensitive_decision = await policy_engine.evaluate_operation(sensitive_context)
    print(f"   🔒 Guest access to sensitive data: {sensitive_decision.allowed}")
    print(f"       Reason: {sensitive_decision.explanation}")
    
    # Get MCP capabilities
    print("\n7. Available MCP capabilities:")
    capabilities = mcp_interface.get_capabilities()
    for cap in capabilities:
        print(f"   • {cap.name}: {cap.description}")
    
    # Collect and show analytics
    print("\n8. Analytics insights...")
    await analytics_engine.collect_metrics()
    dashboard = analytics_engine.get_dashboard_data()
    
    repo_stats = dashboard.get("repository_stats", {})
    print(f"   📊 Repository stats:")
    print(f"      Content models: {repo_stats.get('content_models', 0)}")
    print(f"      Total records: {repo_stats.get('total_records', 0)}")
    
    policy_insights = dashboard.get("policy_insights", {})
    print(f"   🔍 Policy insights:")
    print(f"      Total decisions: {policy_insights.get('total_decisions', 0)}")
    print(f"      Approval rate: {policy_insights.get('approval_rate', 0):.1%}")
    
    # Cleanup
    repository.close()
    print("\n✅ Example completed successfully!")


if __name__ == "__main__":
    asyncio.run(main())