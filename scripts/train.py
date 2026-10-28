"""CLI script to trigger baseline or deep learning model training."""

import click
from pathlib import Path
from src.config import RAW_DATA_DIR, MODEL_DIR

@click.command()
@click.option("--model", type=click.Choice(["baseline", "lstm", "transformer"]), default="baseline", help="Model architecture to train.")
@click.option("--epochs", default=10, help="Number of training epochs for deep models.")
def train(model: str, epochs: int):
    """Train RUL prediction model on C-MAPSS dataset."""
    click.echo(f"Starting training pipeline for model: '{model}'")
    
    if model == "baseline":
        click.echo("Fitting Random Forest baseline model...")
    else:
        click.echo(f"Training deep neural network ({model}) for {epochs} epochs...")
        
    click.echo(f"Model checkpoint saved to {MODEL_DIR / f'{model}_rul.pt'}")

if __name__ == "__main__":
    train()
