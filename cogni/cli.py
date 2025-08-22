"""Command-line interface for Cogni."""

from datetime import datetime
from pathlib import Path

import click
import uvicorn

from . import ContentModel, SemanticField, SemanticRepository


@click.group()
@click.version_option(version="1.0.0")
def main():
    """Cogni - AI-native semantic content management system."""
    pass


@main.command()
@click.option("--host", default="0.0.0.0", help="Host to bind to")
@click.option("--port", default=8000, help="Port to bind to")
@click.option("--reload", is_flag=True, help="Enable auto-reload")
@click.option("--workers", default=1, help="Number of workers")
def serve(host: str, port: int, reload: bool, workers: int):
    """Start the Cogni API server."""
    click.echo(f"🚀 Starting Cogni server on {host}:{port}")

    uvicorn.run(
        "cogni.api.main:app",
        host=host,
        port=port,
        reload=reload,
        workers=workers if not reload else 1,
        log_level="info",
    )


@main.command()
@click.argument("data_path", default="./semantic_cms_data")
def init(data_path: str):
    """Initialize a new Cogni repository."""
    click.echo(f"🔧 Initializing Cogni repository at {data_path}")

    # Create repository
    repo = SemanticRepository(data_path)

    # Create example content model
    example_model = ContentModel(
        name="example_model",
        version="1.0",
        fields=[
            SemanticField(
                name="id",
                data_type="string",
                semantic_type="unique_identifier",
                privacy_level="internal",
                business_rules=["required", "unique"],
                description="Unique record identifier",
            ),
            SemanticField(
                name="title",
                data_type="string",
                semantic_type="display_name",
                privacy_level="public",
                business_rules=["required"],
                description="Record title",
            ),
        ],
        relationships={},
        governance_rules={"retention_period": "1_year"},
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )

    repo.register_content_model(example_model)

    click.echo("✅ Repository initialized with example content model")
    click.echo(f"📂 Data path: {Path(data_path).absolute()}")
    click.echo("🌐 Start server with: cogni serve")


@main.command()
@click.argument("data_path", default="./semantic_cms_data")
def status(data_path: str):
    """Show repository status and statistics."""
    try:
        repo = SemanticRepository(data_path)

        # Get schema files
        schema_files = list(repo.schema_path.glob("*.json"))

        click.echo("📊 Cogni Repository Status")
        click.echo("=" * 30)
        click.echo(f"📂 Data path: {Path(data_path).absolute()}")
        click.echo(f"📋 Content models: {len(schema_files)}")

        if schema_files:
            click.echo("\n🗂️  Available Models:")
            for file in schema_files:
                model_name = file.stem.split("_v")[0]
                version = file.stem.split("_v")[1] if "_v" in file.stem else "unknown"
                click.echo(f"  • {model_name} (v{version})")

        # Try to get record counts
        try:
            total_records = 0
            click.echo("\n📈 Record Counts:")

            for file in schema_files:
                model_name = file.stem.split("_v")[0]
                try:
                    result = repo.query(f"SELECT COUNT(*) as count FROM {model_name}")
                    count = result.iloc[0]["count"] if not result.empty else 0
                    total_records += count
                    click.echo(f"  • {model_name}: {count:,} records")
                except:
                    click.echo(f"  • {model_name}: No data yet")

            click.echo(f"\n🔢 Total records: {total_records:,}")

        except Exception as e:
            click.echo(f"\n⚠️  Could not get record counts: {e}")

        repo.close()

    except Exception as e:
        click.echo(f"❌ Error accessing repository: {e}")
        click.echo("💡 Try running 'cogni init' first")


@main.command()
@click.argument("model_name")
@click.argument("data_path", default="./semantic_cms_data")
def describe(model_name: str, data_path: str):
    """Describe a content model's semantic metadata."""
    try:
        repo = SemanticRepository(data_path)
        metadata = repo.get_schema_metadata(model_name)

        click.echo(f"📋 Content Model: {model_name}")
        click.echo("=" * 40)
        click.echo(f"Version: {metadata['version']}")
        click.echo(f"Fields: {len(metadata['fields'])}")

        click.echo("\n🏷️  Field Details:")
        for field in metadata["fields"]:
            click.echo(f"  • {field['name']}")
            click.echo(f"    Type: {field['semantic_type']}")
            click.echo(f"    Privacy: {field['privacy_level']}")
            click.echo(f"    Description: {field['description']}")
            click.echo()

        repo.close()

    except Exception as e:
        click.echo(f"❌ Error: {e}")


if __name__ == "__main__":
    main()
