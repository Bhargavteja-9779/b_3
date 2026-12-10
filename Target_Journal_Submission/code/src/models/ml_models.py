"""Non-linear learners on raw marker dosages with FIXED, pre-registered hyper-parameters (no tuning on validation data)."""
import numpy as np

class LightGBMModel:
    name = "lightgbm"
    def __init__(self, seed=0, params=None):
        self.seed = seed
        self.params = dict(n_estimators=150, learning_rate=0.05, num_leaves=8, min_child_samples=10, subsample=0.8, subsample_freq=1,
                           colsample_bytree=0.2, reg_lambda=1.0, n_jobs=1, verbose=-1)
        if params: self.params.update(params)
    def fit(self, X, y):
        import lightgbm as lgb
        self.m = lgb.LGBMRegressor(random_state=self.seed, **self.params).fit(X, y)
        return self
    def predict(self, X):
        return self.m.predict(X)

class MLPModel:
    """Two-layer perceptron (PyTorch) on standardised markers; early stopping on an inner 10 % split of the TRAINING data only."""
    name = "mlp"
    def __init__(self, seed=0, device="cpu", hidden=64, dropout=0.3, wd=1e-2, lr=1e-3, epochs=120, patience=15):
        self.seed, self.device, self.hidden, self.dropout, self.wd, self.lr, self.epochs, self.patience = seed, device, hidden, dropout, wd, lr, epochs, patience
    def _net(self, p):
        import torch.nn as nn
        return nn.Sequential(nn.Dropout(0.1), nn.Linear(p, self.hidden), nn.ReLU(), nn.Dropout(self.dropout), nn.Linear(self.hidden, 1))
    def fit(self, X, y):
        import torch
        torch.manual_seed(self.seed)
        self.mx, self.sx = X.mean(0), X.std(0) + 1e-6
        self.my, self.sy = y.mean(), y.std() + 1e-9
        Xs = torch.tensor((X - self.mx) / self.sx, dtype=torch.float32, device=self.device)
        ys = torch.tensor((y - self.my) / self.sy, dtype=torch.float32, device=self.device)[:, None]
        g = torch.Generator().manual_seed(self.seed); perm = torch.randperm(len(ys), generator=g).to(self.device)
        nv = max(10, len(ys) // 10); va, tr = perm[:nv], perm[nv:]
        net = self._net(X.shape[1]).to(self.device)
        opt = torch.optim.AdamW(net.parameters(), lr=self.lr, weight_decay=self.wd)
        best, bad, best_state = 1e9, 0, None
        for ep in range(self.epochs):
            net.train()
            for b in torch.split(tr[torch.randperm(len(tr), generator=g).to(self.device)], 64):
                opt.zero_grad(); loss = ((net(Xs[b]) - ys[b]) ** 2).mean(); loss.backward(); opt.step()
            net.eval()
            with torch.no_grad(): vl = float(((net(Xs[va]) - ys[va]) ** 2).mean())
            if vl < best - 1e-4: best, bad, best_state = vl, 0, {k: v.clone() for k, v in net.state_dict().items()}
            else:
                bad += 1
                if bad >= self.patience: break
        net.load_state_dict(best_state); self.net = net.eval()
        return self
    def predict(self, X):
        import torch
        with torch.no_grad():
            Xs = torch.tensor((X - self.mx) / self.sx, dtype=torch.float32, device=self.device)
            return self.net(Xs).cpu().numpy().ravel() * self.sy + self.my
