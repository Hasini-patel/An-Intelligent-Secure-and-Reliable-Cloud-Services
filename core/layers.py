import pennylane as qml
import numpy as np
from typing import List

class ToffoliVariationalLayer:
    def __init__(self, n_qubits: int, layer_id: int):
        self.n = n_qubits
        self.lid = layer_id

    def apply(self, params: np.ndarray, wires: List[int]):
        n = len(wires)
        # Rotational Block
        for i, w in enumerate(wires):
            qml.Rot(params[3*i], params[3*i+1], params[3*i+2], wires=w)
        
        # Toffoli Entanglement (Even/Odd)
        for start in [0, 1]:
            for i in range(start, n - 2, 2):
                qml.Toffoli(wires=[wires[i], wires[i+1], wires[i+2]])

        # CNOT Mixing
        for start in [0, 1]:
            for i in range(start, n - 1, 2):
                qml.CNOT(wires=[wires[i], wires[i+1]])