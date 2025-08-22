"""Example AI agent integration using Cogni MCP interface."""

import asyncio
import json
from typing import Dict, Any

from cogni import (
    SemanticRepository,
    MLPolicyEngine,
    MCPInterface,
    ContentModel,
    SemanticField
)
from datetime import datetime


class SimpleAIAgent:
    """Example AI agent that uses Cogni's MCP interface."""
    
    def __init__(self, mcp_interface: MCPInterface, agent_id: str = "ai_agent_001"):
        self.mcp = mcp_interface
        self.agent_id = agent_id
        self.capabilities_cache = None
    
    async def discover_capabilities(self) -> Dict[str, Any]:
        """Discover what capabilities are available."""
        if not self.capabilities_cache:
            result = await self.mcp.execute_capability(
                "discover_content_models",
                {},
                self.agent_id
            )
            self.capabilities_cache = result
        return self.capabilities_cache
    
    async def analyze_data_structure(self, model_name: str) -> Dict[str, Any]:
        """Analyze the semantic structure of a content model."""
        metadata = await self.mcp.execute_capability(
            "get_semantic_metadata",
            {"content_model": model_name},
            self.agent_id
        )
        
        analysis = {
            "model_name": model_name,
            "field_count": len(metadata["metadata"]["fields"]),
            "privacy_distribution": {},
            "semantic_types": {},
            "business_rules": {},
            "recommendations": []
        }
        
        # Analyze privacy levels
        privacy_levels = metadata["semantic_analysis"]["fields_by_privacy_level"]
        total_fields = sum(len(fields) for fields in privacy_levels.values())
        
        for level, fields in privacy_levels.items():
            analysis["privacy_distribution"][level] = {
                "count": len(fields),
                "percentage": (len(fields) / total_fields * 100) if total_fields > 0 else 0,
                "fields": fields
            }
        
        # Analyze semantic types and business rules
        for field in metadata["metadata"]["fields"]:
            semantic_type = field["semantic_type"]
            analysis["semantic_types"][semantic_type] = analysis["semantic_types"].get(semantic_type, 0) + 1
            
            # Extract business rules (would be in the full field data)
            # This is simplified for the example
            
        # Generate recommendations
        sensitive_percentage = analysis["privacy_distribution"].get("sensitive", {}).get("percentage", 0)
        if sensitive_percentage > 50:
            analysis["recommendations"].append(
                "High percentage of sensitive fields detected - ensure proper access controls"
            )
        
        if analysis["privacy_distribution"].get("public", {}).get("count", 0) == 0:
            analysis["recommendations"].append(
                "No public fields found - consider making some fields public for basic queries"
            )
        
        return analysis
    
    async def suggest_queries(self, intent: str, model_name: str = None) -> Dict[str, Any]:
        """Generate query suggestions based on intent."""
        suggestions = await self.mcp.execute_capability(
            "suggest_query",
            {"intent": intent, "content_model": model_name},
            self.agent_id
        )
        
        # Enhance suggestions with safety analysis
        enhanced_suggestions = []
        for i, (query, explanation) in enumerate(zip(suggestions["suggestions"], suggestions["explanations"])):
            # Validate query safety
            is_safe = await self.validate_query_safety(query, model_name)
            
            enhanced_suggestions.append({
                "query": query,
                "explanation": explanation,
                "safety_check": is_safe,
                "rank": i + 1
            })
        
        return {
            "intent": intent,
            "model": model_name,
            "suggestions": enhanced_suggestions,
            "total_suggestions": len(enhanced_suggestions)
        }
    
    async def validate_query_safety(self, query: str, model_name: str = None) -> Dict[str, Any]:
        """Validate if a query is safe to execute."""
        # Check with policy engine first
        validation = await self.mcp.execute_capability(
            "validate_operation",
            {
                "operation": {
                    "user_id": self.agent_id,
                    "operation": "read",
                    "resource": model_name or "query",
                    "data": {"query": query}
                }
            },
            self.agent_id
        )
        
        decision = validation["decision"]
        
        return {
            "allowed": decision["allowed"],
            "confidence": decision["confidence"],
            "explanation": decision["explanation"],
            "suggestions": decision.get("suggested_alternatives", [])
        }
    
    async def smart_query(self, natural_language_query: str) -> Dict[str, Any]:
        """Convert natural language to SQL and execute safely."""
        # This would typically use an LLM to convert natural language to SQL
        # For this example, we'll simulate some common patterns
        
        query_map = {
            "show all people": "SELECT * FROM persons LIMIT 10",
            "count employees": "SELECT COUNT(*) as total_employees FROM persons",
            "group by department": "SELECT department, COUNT(*) as count FROM persons GROUP BY department",
            "find engineers": "SELECT * FROM persons WHERE department = 'Engineering'",
        }
        
        # Find closest match (simplified)
        sql_query = None
        for pattern, query in query_map.items():
            if pattern.lower() in natural_language_query.lower():
                sql_query = query
                break
        
        if not sql_query:
            return {
                "error": "Could not understand query",
                "suggestions": list(query_map.keys())
            }
        
        # Validate safety
        safety_check = await self.validate_query_safety(sql_query, "persons")
        
        if not safety_check["allowed"]:
            return {
                "error": "Query not allowed by policy",
                "reason": safety_check["explanation"],
                "suggestions": safety_check["suggestions"],
                "generated_query": sql_query
            }
        
        # Execute query
        try:
            result = await self.mcp.execute_capability(
                "query_semantic_data",
                {"query": sql_query},
                self.agent_id
            )
            
            return {
                "natural_query": natural_language_query,
                "generated_sql": sql_query,
                "safety_check": safety_check,
                "result": result,
                "record_count": len(result.get("data", [])),
                "execution_successful": True
            }
        
        except Exception as e:
            return {
                "error": str(e),
                "natural_query": natural_language_query,
                "generated_sql": sql_query,
                "execution_successful": False
            }


async def main():
    """Demonstrate AI agent integration with Cogni."""
    print("🤖 AI Agent Integration Example")
    print("=" * 40)
    
    # Set up Cogni components
    repository = SemanticRepository("./ai_agent_data")
    policy_engine = MLPolicyEngine(repository)
    mcp_interface = MCPInterface(repository, policy_engine)
    
    # Create and register a sample model (reusing from basic example)
    print("1. Setting up test data...")
    
    person_model = ContentModel(
        name="persons",
        version="1.0",
        fields=[
            SemanticField(
                name="id", data_type="string", semantic_type="unique_identifier",
                privacy_level="internal", business_rules=["required", "unique"],
                description="Person ID"
            ),
            SemanticField(
                name="name", data_type="string", semantic_type="personal_identifier",
                privacy_level="sensitive", business_rules=["required"],
                description="Full name"
            ),
            SemanticField(
                name="department", data_type="string", semantic_type="organizational_data",
                privacy_level="public", business_rules=[],
                description="Department name"
            )
        ],
        relationships={}, governance_rules={},
        created_at=datetime.now(), updated_at=datetime.now()
    )
    
    repository.register_content_model(person_model)
    
    # Add sample data
    sample_data = [
        {"id": "001", "name": "Alice Johnson", "department": "Engineering"},
        {"id": "002", "name": "Bob Smith", "department": "Marketing"},
        {"id": "003", "name": "Carol Davis", "department": "Engineering"},
        {"id": "004", "name": "David Wilson", "department": "Sales"}
    ]
    repository.write_data("persons", sample_data)
    
    # Create AI agent
    print("\n2. Initializing AI agent...")
    agent = SimpleAIAgent(mcp_interface, "smart_assistant")
    
    # Discover capabilities
    print("\n3. Agent discovering capabilities...")
    capabilities = await agent.discover_capabilities()
    print(f"   📋 Found {capabilities['summary']['total_models']} content models")
    
    # Analyze data structure
    print("\n4. Agent analyzing data structure...")
    analysis = await agent.analyze_data_structure("persons")
    print(f"   🔍 Model analysis for '{analysis['model_name']}':")
    print(f"      Fields: {analysis['field_count']}")
    print(f"      Privacy distribution:")
    for level, info in analysis["privacy_distribution"].items():
        print(f"        {level}: {info['count']} fields ({info['percentage']:.1f}%)")
    
    if analysis["recommendations"]:
        print(f"      💡 Recommendations:")
        for rec in analysis["recommendations"]:
            print(f"        • {rec}")
    
    # Test query suggestions
    print("\n5. Agent generating query suggestions...")
    suggestions = await agent.suggest_queries("show me department statistics", "persons")
    print(f"   💭 Query suggestions for: '{suggestions['intent']}'")
    for i, sugg in enumerate(suggestions["suggestions"][:3], 1):
        print(f"      {i}. {sugg['query']}")
        print(f"         📝 {sugg['explanation']}")
        print(f"         🔒 Safe: {sugg['safety_check']['allowed']}")
    
    # Test natural language queries
    print("\n6. Agent processing natural language queries...")
    
    test_queries = [
        "count employees",
        "group by department", 
        "show all people"
    ]
    
    for nl_query in test_queries:
        print(f"\n   🗣️  Query: '{nl_query}'")
        result = await agent.smart_query(nl_query)
        
        if result.get("execution_successful"):
            print(f"      ✅ Generated SQL: {result['generated_sql']}")
            print(f"      📊 Results: {result['record_count']} records")
            print(f"      🔐 Policy confidence: {result['safety_check']['confidence']}")
        else:
            print(f"      ❌ Error: {result.get('error', 'Unknown error')}")
            if 'suggestions' in result:
                print(f"      💡 Suggestions: {', '.join(result['suggestions'])}")
    
    # Test policy enforcement
    print("\n7. Testing policy enforcement...")
    restricted_query = "SELECT name FROM persons"  # Accessing sensitive field
    safety_check = await agent.validate_query_safety(restricted_query, "persons")
    
    print(f"   🔒 Restricted query safety check:")
    print(f"      Query: {restricted_query}")
    print(f"      Allowed: {safety_check['allowed']}")
    print(f"      Reason: {safety_check['explanation']}")
    
    # Cleanup
    repository.close()
    print("\n✅ AI agent integration example completed!")


if __name__ == "__main__":
    asyncio.run(main())