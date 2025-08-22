"""Semantic repository implementation using Parquet and DuckDB."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import duckdb
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from ..models.content_model import ContentModel


class SemanticRepository:
    """Parquet-based repository with semantic metadata."""

    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.data_path = self.base_path / "data"
        self.schema_path = self.base_path / "schemas"
        self.metadata_path = self.base_path / "metadata"

        # Ensure directories exist
        for path in [self.data_path, self.schema_path, self.metadata_path]:
            path.mkdir(parents=True, exist_ok=True)

        # Initialize DuckDB connection
        self.db = duckdb.connect(":memory:")
        self._setup_duckdb()

    def _setup_duckdb(self):
        """Configure DuckDB for optimal Parquet performance."""
        self.db.execute("INSTALL parquet;")
        self.db.execute("LOAD parquet;")
        # Note: DuckDB optimizer is enabled by default in newer versions

    def register_content_model(self, model: ContentModel) -> pa.Schema:
        """Register a new content model with semantic metadata."""
        schema_file = self.schema_path / f"{model.name}_v{model.version}.json"
        with open(schema_file, "w") as f:
            json.dump(model.dict(), f, indent=2, default=str)

        # Create corresponding Parquet schema with embedded metadata
        fields = []
        for field in model.fields:
            # Embed semantic metadata in Parquet field metadata
            metadata = {
                "semantic_type": field.semantic_type,
                "privacy_level": field.privacy_level,
                "business_rules": json.dumps(field.business_rules),
                "description": field.description,
            }

            # Map to PyArrow types
            if field.data_type == "string":
                pa_field = pa.field(field.name, pa.string(), metadata=metadata)
            elif field.data_type == "integer":
                pa_field = pa.field(field.name, pa.int64(), metadata=metadata)
            elif field.data_type == "timestamp":
                pa_field = pa.field(field.name, pa.timestamp("us"), metadata=metadata)
            elif field.data_type == "float":
                pa_field = pa.field(field.name, pa.float64(), metadata=metadata)
            elif field.data_type == "boolean":
                pa_field = pa.field(field.name, pa.bool_(), metadata=metadata)
            else:
                pa_field = pa.field(field.name, pa.string(), metadata=metadata)

            fields.append(pa_field)

        schema = pa.schema(
            fields,
            metadata={
                "content_model": model.name,
                "version": model.version,
                "created_at": str(model.created_at),
            },
        )

        return schema

    def write_data(
        self,
        content_model: str,
        data: List[Dict[str, Any]],
        partition_cols: Optional[List[str]] = None,
    ):
        """Write data to Parquet with semantic validation."""
        # Load content model for validation
        model = self.get_content_model(content_model)

        # Convert to DataFrame and apply semantic validation
        df = pd.DataFrame(data)
        validated_df = self._validate_semantics(df, model)

        # Add default partitioning columns if they exist
        if partition_cols is None:
            partition_cols = []
            if "year" in validated_df.columns and "month" in validated_df.columns:
                partition_cols = ["year", "month"]

        # Write to partitioned Parquet
        table = pa.Table.from_pandas(validated_df)

        output_path = self.data_path / content_model
        pq.write_to_dataset(
            table,
            root_path=str(output_path),
            partition_cols=partition_cols if partition_cols else None,
            existing_data_behavior="overwrite_or_ignore",
        )

        # Register with DuckDB for querying
        self.db.execute(
            f"""
            CREATE OR REPLACE VIEW {content_model} AS 
            SELECT * FROM read_parquet('{output_path}/**/*.parquet')
        """
        )

    def _validate_semantics(
        self, df: pd.DataFrame, model: ContentModel
    ) -> pd.DataFrame:
        """Apply semantic validation rules."""
        for field in model.fields:
            if field.name in df.columns:
                # Apply business rules
                for rule in field.business_rules:
                    if rule == "required" and df[field.name].isna().any():
                        raise ValueError(f"Required field {field.name} has null values")
                    elif rule == "unique" and df[field.name].duplicated().any():
                        raise ValueError(
                            f"Field {field.name} must be unique but has duplicates"
                        )
                    elif rule.startswith("min_length:"):
                        min_len = int(rule.split(":")[1])
                        if (df[field.name].astype(str).str.len() < min_len).any():
                            raise ValueError(
                                f"Field {field.name} must have minimum length {min_len}"
                            )
                    elif rule.startswith("max_length:"):
                        max_len = int(rule.split(":")[1])
                        if (df[field.name].astype(str).str.len() > max_len).any():
                            raise ValueError(
                                f"Field {field.name} must have maximum length {max_len}"
                            )

                # Apply validation patterns
                for pattern in field.validation_patterns:
                    if pattern == "email_format":
                        email_pattern = (
                            r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
                        )
                        invalid_emails = (
                            ~df[field.name].astype(str).str.match(email_pattern)
                        )
                        if invalid_emails.any():
                            raise ValueError(
                                f"Field {field.name} contains invalid email addresses"
                            )

        return df

    def get_content_model(self, name: str) -> ContentModel:
        """Retrieve content model by name."""
        schema_files = list(self.schema_path.glob(f"{name}_v*.json"))
        if not schema_files:
            raise ValueError(f"Content model {name} not found")

        # Get latest version
        latest_file = max(schema_files, key=lambda x: x.stat().st_mtime)
        with open(latest_file) as f:
            data = json.load(f)

        return ContentModel(**data)

    def query(self, sql: str) -> pd.DataFrame:
        """Execute semantic-aware queries."""
        return self.db.execute(sql).df()

    def get_schema_metadata(self, content_model: str) -> Dict[str, Any]:
        """Get semantic metadata for a content model."""
        model = self.get_content_model(content_model)
        return {
            "name": model.name,
            "version": model.version,
            "fields": [
                {
                    "name": field.name,
                    "semantic_type": field.semantic_type,
                    "privacy_level": field.privacy_level,
                    "description": field.description,
                }
                for field in model.fields
            ],
        }

    def close(self):
        """Close the DuckDB connection."""
        if self.db:
            self.db.close()
