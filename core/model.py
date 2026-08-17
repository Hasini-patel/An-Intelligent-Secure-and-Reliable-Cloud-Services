import pennylane as qml
import numpy as np
from core.layers import ToffoliVariationalLayer
from core.encoder import QuantumEncoder

class TGQANNModel:
    def __init__(self, n_qubits: int = 8, n_layers: int = 4, backend: str = 'lightning.qubit'):
        self.n_qubits = n_qubits
        self.n_layers = n_layers
        self.encoder = QuantumEncoder(n_qubits, backend)
        self.layers = [ToffoliVariationalLayer(n_qubits, d) for d in range(n_layers)]
        self.dev = self.encoder.dev
        
        # Initialize params: D layers × 3n params (for Rot gates)
        self.params = np.random.uniform(-np.pi, np.pi, (n_layers, 3 * n_qubits))
        self._build_qnode()

    def _build_qnode(self):
        @qml.qnode(self.dev, diff_method='parameter-shift')
        def circuit(features, params):
            # 1. Encoding
            self.encoder.angle_encode(features)
            
            # 2. Variational layers
            wires = list(range(self.n_qubits))
            for d, layer in enumerate(self.layers):
                layer.apply(params[d], wires)
                
            return qml.expval(qml.PauliZ(0))

        self.qnode = circuit

    def predict(self, features: np.ndarray) -> float:
        expval = float(self.qnode(features, self.params))
        return (1.0 - expval) / 2.0  # Map range [-1, 1] to [0, 1] probability