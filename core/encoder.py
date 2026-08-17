import pennylane as qml
import numpy as np

class QuantumEncoder:
    def __init__(self, n_qubits: int, backend: str = 'lightning.qubit'):
        self.n_qubits = n_qubits
        self.dev = qml.device(backend, wires=n_qubits)

    def angle_encode(self, features: np.ndarray):
        """Standard Angle encoding with CNOT entanglement."""
        scaled = np.arctan(features) * 2
        for i, phi in enumerate(scaled[:self.n_qubits]):
            qml.RY(phi, wires=i)
        for i in range(self.n_qubits - 1):
            qml.CNOT(wires=[i, i+1])