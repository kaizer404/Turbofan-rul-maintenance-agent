import numpy as np

try:
    import torch
    import torch.nn as nn
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    nn = type('nn', (), {'Module': object})

class LSTM_RULEstimator(nn.Module):
    """LSTM network for time-series RUL prediction with Monte Carlo Dropout uncertainty."""
    def __init__(self, input_dim: int, hidden_dim: int = 64, num_layers: int = 2, dropout: float = 0.2):
        if not TORCH_AVAILABLE:
            raise ImportError("PyTorch is required for LSTM_RULEstimator. Please install torch.")
        super().__init__()
        self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers=num_layers, batch_first=True, dropout=dropout)
        self.fc = nn.Sequential(
            nn.Linear(hidden_dim, 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, 1)
        )
        
    def forward(self, x):
        out, _ = self.lstm(x)
        out = out[:, -1, :]  # Last time step
        return self.fc(out)

    def predict_with_uncertainty(self, x, n_samples: int = 20) -> tuple[np.ndarray, np.ndarray]:
        """Runs Monte Carlo dropout forward passes to compute mean RUL and 95% Confidence Interval."""
        self.train()  # Enable dropout during inference
        preds = []
        with torch.no_grad():
            for _ in range(n_samples):
                preds.append(self.forward(x).cpu().numpy().squeeze())
        preds = np.array(preds)
        mean_rul = np.mean(preds, axis=0)
        std_rul = np.std(preds, axis=0)
        ci_lower = mean_rul - 1.96 * std_rul
        ci_upper = mean_rul + 1.96 * std_rul
        return mean_rul, (ci_lower, ci_upper)

