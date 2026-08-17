import numpy as np

class QAdamOptimiser:
    def __init__(self, lr=0.01, beta1=0.9, beta2=0.999, n_shots=1024):
        self.lr = lr
        self.beta1, self.beta2 = beta1, beta2
        self.eps_q = 1.0 / (2.0 * np.sqrt(n_shots)) # Quantum-specific epsilon
        self.t = 0
        self.m = None  
        self.v = None  

    def step(self, params: np.ndarray, grad_fn) -> np.ndarray:
        grads = grad_fn(params)
        if self.m is None:
            self.m = np.zeros_like(params)
            self.v = np.zeros_like(params)
            
        self.t += 1
        self.m = self.beta1 * self.m + (1 - self.beta1) * grads
        self.v = self.beta2 * self.v + (1 - self.beta2) * (grads**2)
        
        m_hat = self.m / (1 - self.beta1**self.t)
        v_hat = self.v / (1 - self.beta2**self.t)
        
        return params - self.lr * m_hat / (np.sqrt(v_hat) + self.eps_q)