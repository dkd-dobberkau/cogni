"""Analytics engine for comprehensive system monitoring."""

import json
from datetime import datetime, timedelta
from typing import Any, Dict, List

from ..policy.ml_policy_engine import MLPolicyEngine
from ..repository.semantic_repository import SemanticRepository


class AnalyticsEngine:
    """Comprehensive analytics for the semantic CMS."""

    def __init__(self, repository: SemanticRepository, policy_engine: MLPolicyEngine):
        self.repository = repository
        self.policy_engine = policy_engine
        self.metrics = {}
        self.metrics_history = []
        self.performance_logs = []

    async def collect_metrics(self):
        """Collect system-wide metrics."""
        current_metrics = {
            "timestamp": datetime.now().isoformat(),
            "repository_stats": self._get_repository_stats(),
            "policy_insights": self.policy_engine.get_policy_insights(),
            "performance_metrics": self._get_performance_metrics(),
            "content_evolution": self._analyze_content_evolution(),
            "system_health": self._check_system_health(),
        }

        self.metrics = current_metrics
        self.metrics_history.append(current_metrics)

        # Keep only last 24 hours of metrics
        cutoff_time = datetime.now() - timedelta(hours=24)
        self.metrics_history = [
            m
            for m in self.metrics_history
            if datetime.fromisoformat(m["timestamp"]) > cutoff_time
        ]

    def _get_repository_stats(self) -> Dict[str, Any]:
        """Get repository statistics."""
        try:
            # Count records across all content models
            tables_query = """
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_type = 'VIEW'
            """

            stats = {
                "content_models": 0,
                "total_records": 0,
                "table_stats": [],
                "storage_size_mb": 0,
            }

            # Get all schema files to count models
            schema_files = list(self.repository.schema_path.glob("*.json"))
            unique_models = set()

            for file in schema_files:
                with open(file) as f:
                    model_data = json.load(f)
                    unique_models.add(model_data["name"])

                    # Try to get record count for this model
                    try:
                        count_result = self.repository.query(
                            f"SELECT COUNT(*) as count FROM {model_data['name']}"
                        )
                        if not count_result.empty:
                            record_count = count_result.iloc[0]["count"]
                            stats["table_stats"].append(
                                {
                                    "name": model_data["name"],
                                    "version": model_data["version"],
                                    "records": record_count,
                                    "fields": len(model_data["fields"]),
                                }
                            )
                            stats["total_records"] += record_count
                    except Exception:
                        # Table view might not exist yet
                        stats["table_stats"].append(
                            {
                                "name": model_data["name"],
                                "version": model_data["version"],
                                "records": 0,
                                "fields": len(model_data["fields"]),
                            }
                        )

            stats["content_models"] = len(unique_models)

            # Calculate storage size
            data_path = self.repository.data_path
            if data_path.exists():
                total_size = sum(f.stat().st_size for f in data_path.rglob("*.parquet"))
                stats["storage_size_mb"] = round(total_size / (1024 * 1024), 2)

            return stats

        except Exception as e:
            return {"error": str(e)}

    def _get_performance_metrics(self) -> Dict[str, Any]:
        """Analyze query performance."""
        # Calculate metrics from performance logs
        if not self.performance_logs:
            return {
                "avg_query_time_ms": 0,
                "max_query_time_ms": 0,
                "min_query_time_ms": 0,
                "total_queries": 0,
                "cache_hit_rate": 0,
                "most_queried_models": [],
            }

        query_times = [
            log["duration_ms"] for log in self.performance_logs if "duration_ms" in log
        ]

        return {
            "avg_query_time_ms": (
                sum(query_times) / len(query_times) if query_times else 0
            ),
            "max_query_time_ms": max(query_times) if query_times else 0,
            "min_query_time_ms": min(query_times) if query_times else 0,
            "total_queries": len(self.performance_logs),
            "cache_hit_rate": self._calculate_cache_hit_rate(),
            "most_queried_models": self._get_most_queried_models(),
        }

    def _analyze_content_evolution(self) -> Dict[str, Any]:
        """Analyze how content patterns are evolving."""
        evolution = {
            "schema_changes": 0,
            "new_semantic_patterns": [],
            "data_quality_trends": "stable",
            "growth_rate": 0,
        }

        # Check for schema changes
        schema_versions = {}
        for file in self.repository.schema_path.glob("*.json"):
            with open(file) as f:
                model = json.load(f)
                name = model["name"]
                version = model["version"]

                if name not in schema_versions:
                    schema_versions[name] = []
                schema_versions[name].append(version)

        # Count models with multiple versions
        evolution["schema_changes"] = sum(
            1 for versions in schema_versions.values() if len(versions) > 1
        )

        # Calculate growth rate if we have historical data
        if len(self.metrics_history) > 1:
            old_records = (
                self.metrics_history[0]
                .get("repository_stats", {})
                .get("total_records", 0)
            )
            new_records = self.metrics.get("repository_stats", {}).get(
                "total_records", 0
            )

            if old_records > 0:
                evolution["growth_rate"] = (
                    (new_records - old_records) / old_records
                ) * 100

        # Analyze data quality trends
        policy_insights = self.policy_engine.get_policy_insights()
        if policy_insights.get("approval_rate", 0) > 0.9:
            evolution["data_quality_trends"] = "improving"
        elif policy_insights.get("approval_rate", 0) < 0.7:
            evolution["data_quality_trends"] = "declining"

        return evolution

    def _check_system_health(self) -> Dict[str, Any]:
        """Check overall system health."""
        health = {
            "status": "healthy",
            "checks": {
                "repository": "ok",
                "policy_engine": "ok",
                "storage": "ok",
                "performance": "ok",
            },
            "warnings": [],
            "errors": [],
        }

        # Check repository
        try:
            self.repository.db.execute("SELECT 1").fetchone()
        except Exception as e:
            health["checks"]["repository"] = "error"
            health["errors"].append(f"Repository check failed: {str(e)}")
            health["status"] = "unhealthy"

        # Check storage space
        stats = self.metrics.get("repository_stats", {})
        if stats.get("storage_size_mb", 0) > 1000:  # Warning if > 1GB
            health["warnings"].append("Storage usage exceeds 1GB")
            health["checks"]["storage"] = "warning"

        # Check performance
        perf = self.metrics.get("performance_metrics", {})
        if perf.get("avg_query_time_ms", 0) > 100:
            health["warnings"].append("Average query time exceeds 100ms")
            health["checks"]["performance"] = "warning"

        # Check policy engine
        policy_insights = self.policy_engine.get_policy_insights()
        if policy_insights.get("approval_rate", 1) < 0.5:
            health["warnings"].append("Policy approval rate below 50%")
            health["checks"]["policy_engine"] = "warning"

        # Set overall status
        if health["errors"]:
            health["status"] = "unhealthy"
        elif health["warnings"]:
            health["status"] = "degraded"

        return health

    def _calculate_cache_hit_rate(self) -> float:
        """Calculate cache hit rate from performance logs."""
        if not self.performance_logs:
            return 0.0

        cache_hits = sum(
            1 for log in self.performance_logs if log.get("cache_hit", False)
        )
        return cache_hits / len(self.performance_logs) if self.performance_logs else 0.0

    def _get_most_queried_models(self) -> List[Dict[str, Any]]:
        """Get the most frequently queried models."""
        model_counts = {}

        for log in self.performance_logs:
            model = log.get("model", "unknown")
            model_counts[model] = model_counts.get(model, 0) + 1

        # Sort by count and return top 5
        sorted_models = sorted(model_counts.items(), key=lambda x: x[1], reverse=True)[
            :5
        ]

        return [{"model": model, "queries": count} for model, count in sorted_models]

    def log_performance(
        self,
        operation: str,
        duration_ms: float,
        model: str = None,
        cache_hit: bool = False,
    ):
        """Log performance metrics for operations."""
        self.performance_logs.append(
            {
                "timestamp": datetime.now().isoformat(),
                "operation": operation,
                "duration_ms": duration_ms,
                "model": model,
                "cache_hit": cache_hit,
            }
        )

        # Keep only last 1000 entries
        if len(self.performance_logs) > 1000:
            self.performance_logs = self.performance_logs[-1000:]

    def get_dashboard_data(self) -> Dict[str, Any]:
        """Return data for analytics dashboard."""
        if not self.metrics:
            return {
                "status": "No metrics collected yet",
                "message": "Metrics collection will begin shortly",
            }

        # Add trend analysis
        trends = self._analyze_trends()

        return {**self.metrics, "trends": trends, "summary": self._generate_summary()}

    def _analyze_trends(self) -> Dict[str, Any]:
        """Analyze trends from historical metrics."""
        if len(self.metrics_history) < 2:
            return {"message": "Insufficient data for trend analysis"}

        trends = {"record_growth": [], "query_performance": [], "policy_decisions": []}

        # Analyze record growth
        for i in range(1, min(len(self.metrics_history), 10)):
            prev = (
                self.metrics_history[-i - 1]
                .get("repository_stats", {})
                .get("total_records", 0)
            )
            curr = (
                self.metrics_history[-i]
                .get("repository_stats", {})
                .get("total_records", 0)
            )
            trends["record_growth"].append(
                {
                    "timestamp": self.metrics_history[-i]["timestamp"],
                    "records": curr,
                    "change": curr - prev,
                }
            )

        return trends

    def _generate_summary(self) -> Dict[str, Any]:
        """Generate executive summary of analytics."""
        summary = {
            "health_status": self.metrics.get("system_health", {}).get(
                "status", "unknown"
            ),
            "total_content_models": self.metrics.get("repository_stats", {}).get(
                "content_models", 0
            ),
            "total_records": self.metrics.get("repository_stats", {}).get(
                "total_records", 0
            ),
            "policy_approval_rate": self.metrics.get("policy_insights", {}).get(
                "approval_rate", 0
            ),
            "avg_query_time_ms": self.metrics.get("performance_metrics", {}).get(
                "avg_query_time_ms", 0
            ),
        }

        # Add recommendations
        recommendations = []

        if summary["avg_query_time_ms"] > 100:
            recommendations.append(
                "Consider adding indexes to improve query performance"
            )

        if summary["policy_approval_rate"] < 0.7:
            recommendations.append("Review policy rules - high denial rate detected")

        if self.metrics.get("repository_stats", {}).get("storage_size_mb", 0) > 500:
            recommendations.append("Consider archiving old data to manage storage")

        summary["recommendations"] = recommendations

        return summary
